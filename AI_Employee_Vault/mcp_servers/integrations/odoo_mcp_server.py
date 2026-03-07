#!/usr/bin/env python3
"""
odoo_mcp_server.py - Odoo Community Edition MCP Server

This MCP server provides Odoo integration for the AI Employee via JSON-RPC API.
Supports Odoo 19+ Community and Enterprise editions.

Features:
- Create/Read/Update Invoices
- Manage Payments
- Customer/Vendor Management
- Accounting Reports
- Sales/Purchase Orders

Usage:
    python3 odoo_mcp_server.py --test

Configuration:
    Add to .claude/mcp.json:
    {
      "mcpServers": {
        "odoo": {
          "command": "python3",
          "args": ["mcp_servers/integrations/odoo_mcp_server.py"],
          "env": {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DATABASE": "odoo_db",
            "ODOO_USERNAME": "api@yourcompany.com",
            "ODOO_PASSWORD": "your_password"
          }
        }
      }
    }
"""

import os
import sys
import json
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Any

# MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("MCP SDK not available, running in standalone mode")


class OdooClient:
    """Odoo JSON-RPC API Client"""
    
    def __init__(self, url: str, db: str, username: str, password: str):
        self.url = url.rstrip('/')
        self.db = db
        self.username = username
        self.password = password
        self.uid = None
        self.session_id = None
        
    def _json_rpc(self, endpoint: str, method: str, params: dict = None) -> dict:
        """Make JSON-RPC request to Odoo"""
        url = f"{self.url}/{endpoint}"
        
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params or {},
            "id": 1
        }
        
        headers = {
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            if "error" in result:
                raise Exception(f"Odoo API Error: {result['error'].get('message', 'Unknown error')}")
            
            return result.get("result", {})
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Connection error: {str(e)}")
    
    def authenticate(self) -> bool:
        """Authenticate with Odoo"""
        try:
            result = self._json_rpc(
                "web/session/authenticate",
                "call",
                {
                    "db": self.db,
                    "login": self.username,
                    "password": self.password
                }
            )
            
            if result.get("uid"):
                self.uid = result["uid"]
                self.session_id = result.get("session_id")
                return True
            
            return False
            
        except Exception as e:
            print(f"Authentication failed: {e}")
            return False
    
    def execute_kw(self, model: str, method: str, args: list = None) -> Any:
        """Execute model method"""
        if not self.uid:
            if not self.authenticate():
                raise Exception("Not authenticated")
        
        params = {
            "service": "object",
            "method": "execute_kw",
            "args": [
                self.db,
                self.uid,
                self.password,
                model,
                method
            ] + (args or [])
        }
        
        return self._json_rpc("jsonrpc", "call", params)
    
    # ==================== INVOICE METHODS ====================
    
    def create_invoice(self, partner_id: int, move_type: str = "out_invoice",
                      invoice_lines: list = None, payment_term_id: int = None) -> dict:
        """Create a new invoice"""
        values = {
            "partner_id": partner_id,
            "move_type": move_type,
        }
        
        if invoice_lines:
            values["invoice_line_ids"] = invoice_lines
        
        if payment_term_id:
            values["invoice_payment_term_id"] = payment_term_id
        
        invoice_id = self.execute_kw("account.move", "create", [values])
        
        return {
            "id": invoice_id,
            "status": "created"
        }
    
    def get_invoice(self, invoice_id: int) -> dict:
        """Get invoice details"""
        result = self.execute_kw(
            "account.move",
            "search_read",
            [[["id", "=", invoice_id]]],
            {
                "fields": [
                    "name", "partner_id", "invoice_date", "invoice_date_due",
                    "amount_total", "amount_untaxed", "amount_tax", "state",
                    "payment_state", "move_type"
                ]
            }
        )
        
        return result[0] if result else {}
    
    def search_invoices(self, domain: list = None, limit: int = 10) -> list:
        """Search invoices"""
        return self.execute_kw(
            "account.move",
            "search_read",
            [domain or []],
            {
                "fields": [
                    "name", "partner_id", "invoice_date", "amount_total",
                    "state", "payment_state"
                ],
                "limit": limit
            }
        )
    
    def update_invoice(self, invoice_id: int, values: dict) -> bool:
        """Update invoice"""
        result = self.execute_kw(
            "account.move",
            "write",
            [invoice_id, values]
        )
        return result
    
    def post_invoice(self, invoice_id: int) -> bool:
        """Post invoice (confirm)"""
        return self.execute_kw(
            "account.move",
            "action_post",
            [[invoice_id]]
        )
    
    def register_payment(self, invoice_id: int, amount: float, 
                        payment_date: str = None, journal_id: int = None) -> dict:
        """Register payment for invoice"""
        wizard_values = {
            "invoice_ids": [invoice_id],
            "amount": amount,
            "payment_date": payment_date or datetime.now().strftime('%Y-%m-%d'),
        }
        
        if journal_id:
            wizard_values["journal_id"] = journal_id
        
        # Create payment wizard
        wizard_id = self.execute_kw("account.payment.register", "create", [wizard_values])
        
        # Create payment
        payment_result = self.execute_kw(
            "account.payment.register",
            "create_payments",
            [[wizard_id]]
        )
        
        return payment_result
    
    # ==================== PARTNER METHODS ====================
    
    def create_partner(self, name: str, partner_type: str = "customer",
                      email: str = None, phone: str = None,
                      vat: str = None, property_payment_term_id: int = None) -> dict:
        """Create new partner (customer/vendor)"""
        values = {
            "name": name,
        }
        
        if partner_type == "customer":
            values["customer_rank"] = 1
        elif partner_type == "vendor":
            values["supplier_rank"] = 1
        
        if email:
            values["email"] = email
        
        if phone:
            values["phone"] = phone
        
        if vat:
            values["vat"] = vat
        
        if property_payment_term_id:
            values["property_payment_term_id"] = property_payment_term_id
        
        partner_id = self.execute_kw("res.partner", "create", [values])
        
        return {
            "id": partner_id,
            "name": name,
            "type": partner_type
        }
    
    def search_partners(self, name: str = None, partner_type: str = None,
                       limit: int = 50) -> list:
        """Search partners"""
        domain = []
        
        if name:
            domain.append(["name", "ilike", name])
        
        if partner_type == "customer":
            domain.append(["customer_rank", ">", 0])
        elif partner_type == "vendor":
            domain.append(["supplier_rank", ">", 0])
        
        return self.execute_kw(
            "res.partner",
            "search_read",
            [domain],
            {
                "fields": ["name", "email", "phone", "vat", "city", "country_id"],
                "limit": limit
            }
        )
    
    def get_partner(self, partner_id: int) -> dict:
        """Get partner details"""
        result = self.execute_kw(
            "res.partner",
            "search_read",
            [[["id", "=", partner_id]]],
            {
                "fields": [
                    "name", "email", "phone", "vat", "street", "city",
                    "country_id", "customer_rank", "supplier_rank"
                ]
            }
        )
        
        return result[0] if result else {}
    
    # ==================== PAYMENT METHODS ====================
    
    def create_payment(self, partner_id: int, amount: float,
                      payment_type: str = "inbound",
                      payment_date: str = None,
                      journal_id: int = None) -> dict:
        """Create payment directly"""
        values = {
            "partner_id": partner_id,
            "amount": amount,
            "payment_type": payment_type,  # inbound (receive) or outbound (send)
            "payment_date": payment_date or datetime.now().strftime('%Y-%m-%d'),
            "state": "draft"
        }
        
        if journal_id:
            values["journal_id"] = journal_id
        
        payment_id = self.execute_kw("account.payment", "create", [values])
        
        return {
            "id": payment_id,
            "status": "draft"
        }
    
    def confirm_payment(self, payment_id: int) -> bool:
        """Confirm payment"""
        return self.execute_kw(
            "account.payment",
            "action_confirm",
            [[payment_id]]
        )
    
    # ==================== REPORTING METHODS ====================
    
    def get_account_summary(self, partner_id: int = None) -> dict:
        """Get accounting summary"""
        summary = {
            "total_receivable": 0,
            "total_payable": 0,
            "invoices_count": 0,
            "payments_count": 0
        }
        
        # Get receivables
        receivables = self.execute_kw(
            "account.move",
            "search_read",
            [[
                ["move_type", "in", ["out_invoice", "out_refund"]],
                ["state", "=", "posted"],
                ["payment_state", "!=", "paid"]
            ]],
            {
                "fields": ["amount_total", "amount_residual"],
                "aggregate": ["sum:amount_total", "sum:amount_residual"]
            }
        )
        
        if receivables:
            summary["total_receivable"] = receivables[0].get("amount_total", 0)
        
        # Get payables
        payables = self.execute_kw(
            "account.move",
            "search_read",
            [[
                ["move_type", "in", ["in_invoice", "in_refund"]],
                ["state", "=", "posted"],
                ["payment_state", "!=", "paid"]
            ]],
            {
                "fields": ["amount_total"],
                "aggregate": ["sum:amount_total"]
            }
        )
        
        if payables:
            summary["total_payable"] = payables[0].get("amount_total", 0)
        
        # Count invoices
        summary["invoices_count"] = self.execute_kw(
            "account.move",
            "search_count",
            [[["move_type", "in", ["out_invoice", "in_invoice"]]]]
        )
        
        # Count payments
        summary["payments_count"] = self.execute_kw(
            "account.payment",
            "search_count",
            [[[]]]
        )
        
        return summary
    
    def get_financial_reports(self, report_type: str = "balance_sheet") -> dict:
        """Get financial reports"""
        # This would integrate with Odoo's accounting reports
        # Simplified version for now
        return {
            "type": report_type,
            "date": datetime.now().isoformat(),
            "data": self.get_account_summary()
        }


# Global Odoo client
odoo_client = None


def get_odoo_client() -> Optional[OdooClient]:
    """Get or create Odoo client"""
    global odoo_client
    
    if odoo_client is None:
        url = os.getenv("ODOO_URL", "http://localhost:8069")
        db = os.getenv("ODOO_DATABASE", "odoo_db")
        username = os.getenv("ODOO_USERNAME", "admin")
        password = os.getenv("ODOO_PASSWORD", "admin")
        
        odoo_client = OdooClient(url, db, username, password)
        
        if not odoo_client.authenticate():
            print("Failed to authenticate with Odoo")
            return None
    
    return odoo_client


# ==================== MCP TOOL HANDLERS ====================

async def check_connection_handler(arguments: dict) -> list:
    """Check Odoo connection"""
    client = get_odoo_client()
    
    if client and client.uid:
        return [TextContent(
            type='text',
            text=json.dumps({
                "status": "connected",
                "uid": client.uid,
                "username": client.username
            }, indent=2)
        )]
    else:
        return [TextContent(
            type='text',
            text=json.dumps({"status": "disconnected", "error": "Authentication failed"}, indent=2)
        )]


async def create_invoice_handler(arguments: dict) -> list:
    """Create invoice tool"""
    client = get_odoo_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Odoo"}')]
    
    try:
        result = client.create_invoice(
            partner_id=arguments.get('partner_id'),
            move_type=arguments.get('move_type', 'out_invoice'),
            invoice_lines=arguments.get('invoice_lines'),
            payment_term_id=arguments.get('payment_term_id')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def search_invoices_handler(arguments: dict) -> list:
    """Search invoices tool"""
    client = get_odoo_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Odoo"}')]
    
    try:
        result = client.search_invoices(
            domain=arguments.get('domain', []),
            limit=arguments.get('limit', 10)
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def register_payment_handler(arguments: dict) -> list:
    """Register payment tool"""
    client = get_odoo_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Odoo"}')]
    
    try:
        result = client.register_payment(
            invoice_id=arguments.get('invoice_id'),
            amount=arguments.get('amount'),
            payment_date=arguments.get('payment_date'),
            journal_id=arguments.get('journal_id')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def create_partner_handler(arguments: dict) -> list:
    """Create partner tool"""
    client = get_odoo_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Odoo"}')]
    
    try:
        result = client.create_partner(
            name=arguments.get('name'),
            partner_type=arguments.get('partner_type', 'customer'),
            email=arguments.get('email'),
            phone=arguments.get('phone'),
            vat=arguments.get('vat')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def search_partners_handler(arguments: dict) -> list:
    """Search partners tool"""
    client = get_odoo_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Odoo"}')]
    
    try:
        result = client.search_partners(
            name=arguments.get('name'),
            partner_type=arguments.get('partner_type'),
            limit=arguments.get('limit', 50)
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_account_summary_handler(arguments: dict) -> list:
    """Get account summary tool"""
    client = get_odoo_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Odoo"}')]
    
    try:
        result = client.get_account_summary()
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


def create_mcp_server():
    """Create MCP server with Odoo tools"""
    if not MCP_AVAILABLE:
        return None
    
    server = Server('odoo-mcp')
    
    @server.list_tools()
    async def list_tools():
        return [
            Tool(
                name='odoo_check_connection',
                description='Check connection to Odoo',
                inputSchema={'type': 'object', 'properties': {}}
            ),
            Tool(
                name='odoo_create_invoice',
                description='Create a new invoice in Odoo',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'partner_id': {'type': 'integer', 'description': 'Customer/Vendor ID'},
                        'move_type': {'type': 'string', 'description': 'out_invoice or in_invoice'},
                        'invoice_lines': {'type': 'array', 'description': 'Invoice line items'},
                        'payment_term_id': {'type': 'integer', 'description': 'Payment term ID'}
                    },
                    'required': ['partner_id']
                }
            ),
            Tool(
                name='odoo_search_invoices',
                description='Search invoices in Odoo',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'domain': {'type': 'array', 'description': 'Search domain'},
                        'limit': {'type': 'integer', 'description': 'Max results'}
                    }
                }
            ),
            Tool(
                name='odoo_register_payment',
                description='Register payment for an invoice',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'invoice_id': {'type': 'integer', 'description': 'Invoice ID'},
                        'amount': {'type': 'number', 'description': 'Payment amount'},
                        'payment_date': {'type': 'string', 'description': 'Payment date (YYYY-MM-DD)'},
                        'journal_id': {'type': 'integer', 'description': 'Journal ID'}
                    },
                    'required': ['invoice_id', 'amount']
                }
            ),
            Tool(
                name='odoo_create_partner',
                description='Create a new partner (customer/vendor)',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'name': {'type': 'string', 'description': 'Partner name'},
                        'partner_type': {'type': 'string', 'description': 'customer or vendor'},
                        'email': {'type': 'string', 'description': 'Email address'},
                        'phone': {'type': 'string', 'description': 'Phone number'},
                        'vat': {'type': 'string', 'description': 'VAT number'}
                    },
                    'required': ['name']
                }
            ),
            Tool(
                name='odoo_search_partners',
                description='Search partners',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'name': {'type': 'string', 'description': 'Search by name'},
                        'partner_type': {'type': 'string', 'description': 'customer or vendor'},
                        'limit': {'type': 'integer', 'description': 'Max results'}
                    }
                }
            ),
            Tool(
                name='odoo_get_account_summary',
                description='Get accounting summary',
                inputSchema={'type': 'object', 'properties': {}}
            )
        ]
    
    @server.call_tool()
    async def call_tool(name: str, arguments: dict):
        handlers = {
            'odoo_check_connection': check_connection_handler,
            'odoo_create_invoice': create_invoice_handler,
            'odoo_search_invoices': search_invoices_handler,
            'odoo_register_payment': register_payment_handler,
            'odoo_create_partner': create_partner_handler,
            'odoo_search_partners': search_partners_handler,
            'odoo_get_account_summary': get_account_summary_handler
        }
        
        handler = handlers.get(name)
        if handler:
            return await handler(arguments)
        else:
            return [TextContent(type='text', text=f'Unknown tool: {name}')]
    
    return server


async def run_mcp_server():
    """Run the MCP server"""
    if not MCP_AVAILABLE:
        print("MCP SDK not available")
        return
    
    server = create_mcp_server()
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Odoo MCP Server')
    parser.add_argument('--test', action='store_true', help='Test connection')
    parser.add_argument('--url', help='Odoo URL')
    parser.add_argument('--db', help='Database name')
    parser.add_argument('--username', help='Username')
    parser.add_argument('--password', help='Password')
    args = parser.parse_args()
    
    # Override env vars if provided
    if args.url:
        os.environ['ODOO_URL'] = args.url
    if args.db:
        os.environ['ODOO_DATABASE'] = args.db
    if args.username:
        os.environ['ODOO_USERNAME'] = args.username
    if args.password:
        os.environ['ODOO_PASSWORD'] = args.password
    
    if args.test:
        print("Testing Odoo connection...")
        client = get_odoo_client()
        
        if client and client.uid:
            print(f"✅ Connected to Odoo")
            print(f"   User ID: {client.uid}")
            print(f"   Username: {client.username}")
            
            # Test search
            print("\nTesting invoice search...")
            invoices = client.search_invoices(limit=5)
            print(f"   Found {len(invoices)} invoices")
            
            # Test partner search
            print("\nTesting partner search...")
            partners = client.search_partners(limit=5)
            print(f"   Found {len(partners)} partners")
            
            # Get summary
            print("\nGetting account summary...")
            summary = client.get_account_summary()
            print(f"   Receivables: ${summary.get('total_receivable', 0):,.2f}")
            print(f"   Payables: ${summary.get('total_payable', 0):,.2f}")
            
        else:
            print("❌ Failed to connect to Odoo")
            print("\nSetup instructions:")
            print("1. Install Odoo Community Edition (see odoo/ODOO_SETUP_GUIDE.md)")
            print("2. Create API user in Odoo")
            print("3. Set environment variables:")
            print("   export ODOO_URL=http://localhost:8069")
            print("   export ODOO_DATABASE=your_db")
            print("   export ODOO_USERNAME=api@yourcompany.com")
            print("   export ODOO_PASSWORD=your_password")
    else:
        # Run MCP server
        if MCP_AVAILABLE:
            import asyncio
            print("Starting Odoo MCP Server...")
            asyncio.run(run_mcp_server())
        else:
            print("MCP SDK not available. Run with --test to verify connection.")


if __name__ == '__main__':
    main()
