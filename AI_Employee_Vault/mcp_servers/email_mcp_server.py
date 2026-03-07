#!/usr/bin/env python3
"""
email_mcp_server.py - MCP Server for email operations

This MCP (Model Context Protocol) server provides email capabilities to Claude Code:
- Send emails via Gmail API
- Draft emails for review
- Search/read emails
- Mark emails as read

Usage:
    python email_mcp_server.py

Configuration:
    Add to ~/.config/claude-code/mcp.json or .claude/mcp.json:
    {
      "mcpServers": {
        "email": {
          "command": "python3",
          "args": ["/path/to/email_mcp_server.py"],
          "env": {
            "GMAIL_CREDENTIALS": "/path/to/credentials.json"
          }
        }
      }
    }
"""

import os
import sys
import json
import base64
from pathlib import Path
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("MCP SDK not available, running in standalone mode")

# Gmail API
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False


class EmailService:
    """Email service for sending and managing emails"""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.send', 
              'https://www.googleapis.com/auth/gmail.readonly',
              'https://www.googleapis.com/auth/gmail.modify']
    
    def __init__(self, credentials_path: str = None, token_path: str = None):
        self.credentials_path = Path(credentials_path) if credentials_path else None
        self.token_path = Path(token_path) if token_path else None
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API"""
        if not GMAIL_AVAILABLE:
            return
        
        creds = None
        
        # Try to load existing token
        if self.token_path and self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(
                    self.token_path, self.SCOPES
                )
            except Exception as e:
                creds = None
        
        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except:
                    creds = None
            
            if not creds and self.credentials_path and self.credentials_path.exists():
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, self.SCOPES
                    )
                    creds = flow.run_local_server(port=0, open_browser=False)
                    
                    # Save token
                    if self.token_path:
                        self.token_path.parent.mkdir(parents=True, exist_ok=True)
                        with open(self.token_path, 'w') as f:
                            f.write(creds.to_json())
                except Exception as e:
                    print(f"Authentication failed: {e}")
                    creds = None
        
        if creds:
            try:
                self.service = build('gmail', 'v1', credentials=creds)
            except Exception as e:
                print(f"Could not build service: {e}")
                self.service = None
    
    def send_email(self, to: str, subject: str, body: str, 
                   html: bool = False, attachment_path: str = None) -> dict:
        """
        Send an email.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body
            html: Whether body is HTML
            attachment_path: Optional path to attachment
            
        Returns:
            Dict with status and message_id
        """
        if not self.service:
            return {'status': 'error', 'message': 'Not authenticated'}
        
        try:
            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            
            # Add body
            mime_type = 'html' if html else 'plain'
            message.attach(MIMEText(body, mime_type))
            
            # Add attachment if provided
            if attachment_path and Path(attachment_path).exists():
                from email.mime.base import MIMEBase
                from email import encoders
                
                with open(attachment_path, 'rb') as f:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename={Path(attachment_path).name}'
                    )
                    message.attach(part)
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Send
            sent_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            return {
                'status': 'success',
                'message_id': sent_message['id'],
                'thread_id': sent_message['threadId']
            }
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def create_draft(self, to: str, subject: str, body: str,
                     html: bool = False) -> dict:
        """
        Create a draft email.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body
            html: Whether body is HTML
            
        Returns:
            Dict with status and draft_id
        """
        if not self.service:
            return {'status': 'error', 'message': 'Not authenticated'}
        
        try:
            # Create message
            message = MIMEText(body, 'html' if html else 'plain')
            message['to'] = to
            message['subject'] = subject
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Create draft
            draft = self.service.users().drafts().create(
                userId='me',
                body={'message': {'raw': raw_message}}
            ).execute()
            
            return {
                'status': 'success',
                'draft_id': draft['id'],
                'message_id': draft['message']['id']
            }
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def search_emails(self, query: str, max_results: int = 10) -> list:
        """
        Search emails.
        
        Args:
            query: Gmail search query
            max_results: Maximum results to return
            
        Returns:
            List of email summaries
        """
        if not self.service:
            return []
        
        try:
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for msg in messages:
                full_msg = self.service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='metadata',
                    metadataHeaders=['From', 'To', 'Subject', 'Date']
                ).execute()
                
                headers = {h['name']: h['value'] 
                          for h in full_msg['payload']['headers']}
                
                emails.append({
                    'id': full_msg['id'],
                    'thread_id': full_msg['threadId'],
                    'from': headers.get('From', ''),
                    'to': headers.get('To', ''),
                    'subject': headers.get('Subject', ''),
                    'date': headers.get('Date', ''),
                    'snippet': full_msg.get('snippet', '')
                })
            
            return emails
            
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def mark_as_read(self, message_id: str) -> dict:
        """Mark an email as read"""
        if not self.service:
            return {'status': 'error', 'message': 'Not authenticated'}
        
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            
            return {'status': 'success', 'message_id': message_id}
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}


# Create email service
email_service = None


def get_email_service() -> EmailService:
    """Get or create email service instance"""
    global email_service
    
    if email_service is None:
        credentials_path = os.getenv('GMAIL_CREDENTIALS')
        token_path = os.getenv('GMAIL_TOKEN', 'credentials/gmail_token.json')
        email_service = EmailService(credentials_path, token_path)
    
    return email_service


# MCP Tool handlers
async def send_email_handler(arguments: dict) -> list:
    """Handle send_email tool call"""
    service = get_email_service()
    
    result = service.send_email(
        to=arguments.get('to', ''),
        subject=arguments.get('subject', ''),
        body=arguments.get('body', ''),
        html=arguments.get('html', False),
        attachment_path=arguments.get('attachment_path')
    )
    
    return [TextContent(type='text', text=json.dumps(result, indent=2))]


async def create_draft_handler(arguments: dict) -> list:
    """Handle create_draft tool call"""
    service = get_email_service()
    
    result = service.create_draft(
        to=arguments.get('to', ''),
        subject=arguments.get('subject', ''),
        body=arguments.get('body', ''),
        html=arguments.get('html', False)
    )
    
    return [TextContent(type='text', text=json.dumps(result, indent=2))]


async def search_emails_handler(arguments: dict) -> list:
    """Handle search_emails tool call"""
    service = get_email_service()
    
    emails = service.search_emails(
        query=arguments.get('query', ''),
        max_results=arguments.get('max_results', 10)
    )
    
    return [TextContent(type='text', text=json.dumps(emails, indent=2))]


async def mark_as_read_handler(arguments: dict) -> list:
    """Handle mark_as_read tool call"""
    service = get_email_service()
    
    result = service.mark_as_read(arguments.get('message_id', ''))
    
    return [TextContent(type='text', text=json.dumps(result, indent=2))]


async def check_auth_handler(arguments: dict) -> list:
    """Handle check_auth tool call"""
    service = get_email_service()
    
    if service.service:
        return [TextContent(type='text', text='Email service is authenticated and ready')]
    else:
        return [TextContent(type='text', text='Email service is NOT authenticated. Check credentials.')]


def create_mcp_server():
    """Create MCP server with email tools"""
    if not MCP_AVAILABLE:
        return None
    
    server = Server('email-mcp')
    
    @server.list_tools()
    async def list_tools():
        return [
            Tool(
                name='send_email',
                description='Send an email via Gmail API',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'to': {'type': 'string', 'description': 'Recipient email address'},
                        'subject': {'type': 'string', 'description': 'Email subject'},
                        'body': {'type': 'string', 'description': 'Email body content'},
                        'html': {'type': 'boolean', 'description': 'Whether body is HTML'},
                        'attachment_path': {'type': 'string', 'description': 'Path to attachment file'}
                    },
                    'required': ['to', 'subject', 'body']
                }
            ),
            Tool(
                name='create_draft',
                description='Create a draft email in Gmail',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'to': {'type': 'string', 'description': 'Recipient email address'},
                        'subject': {'type': 'string', 'description': 'Email subject'},
                        'body': {'type': 'string', 'description': 'Email body content'},
                        'html': {'type': 'boolean', 'description': 'Whether body is HTML'}
                    },
                    'required': ['to', 'subject', 'body']
                }
            ),
            Tool(
                name='search_emails',
                description='Search emails in Gmail',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'query': {'type': 'string', 'description': 'Gmail search query'},
                        'max_results': {'type': 'integer', 'description': 'Maximum results'}
                    },
                    'required': ['query']
                }
            ),
            Tool(
                name='mark_as_read',
                description='Mark an email as read',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'message_id': {'type': 'string', 'description': 'Gmail message ID'}
                    },
                    'required': ['message_id']
                }
            ),
            Tool(
                name='check_auth',
                description='Check if email service is authenticated',
                inputSchema={
                    'type': 'object',
                    'properties': {}
                }
            )
        ]
    
    @server.call_tool()
    async def call_tool(name: str, arguments: dict):
        handlers = {
            'send_email': send_email_handler,
            'create_draft': create_draft_handler,
            'search_emails': search_emails_handler,
            'mark_as_read': mark_as_read_handler,
            'check_auth': check_auth_handler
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
    
    parser = argparse.ArgumentParser(description='Email MCP Server')
    parser.add_argument('--credentials', help='Path to Gmail credentials JSON')
    parser.add_argument('--token', help='Path to token file')
    parser.add_argument('--test', action='store_true', help='Run in test mode')
    args = parser.parse_args()
    
    # Set environment variables
    if args.credentials:
        os.environ['GMAIL_CREDENTIALS'] = args.credentials
    if args.token:
        os.environ['GMAIL_TOKEN'] = args.token
    
    if args.test:
        # Test mode - verify authentication
        print("Testing email service...")
        service = get_email_service()
        
        if service.service:
            print("✅ Email service authenticated")
            
            # Test search
            print("\nTesting email search...")
            emails = service.search_emails('is:inbox', max_results=3)
            print(f"Found {len(emails)} emails")
            for email in emails:
                print(f"  - {email['subject']}")
        else:
            print("❌ Email service not authenticated")
            print("\nSetup instructions:")
            print("1. Get Gmail credentials from Google Cloud Console")
            print("2. Set GMAIL_CREDENTIALS environment variable")
            print("3. Run this script to authenticate")
    else:
        # Run MCP server
        if MCP_AVAILABLE:
            import asyncio
            print("Starting Email MCP Server...")
            asyncio.run(run_mcp_server())
        else:
            print("MCP SDK not available. Run with --test to verify authentication.")


if __name__ == '__main__':
    main()
