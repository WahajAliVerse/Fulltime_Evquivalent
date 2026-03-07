#!/usr/bin/env python3
"""
approval_manager.py - Human-in-the-Loop Approval Workflow Manager

This script manages the approval workflow for sensitive actions:
- Review pending approvals
- Batch approve/reject
- Set auto-approval rules
- Track approval history

Usage:
    python approval_manager.py /path/to/vault --list       # List pending approvals
    python approval_manager.py /path/to/vault --approve 1  # Approve item #1
    python approval_manager.py /path/to/vault --reject 2   # Reject item #2
    python approval_manager.py /path/to/vault --approve-all # Approve all safe items
    python approval_manager.py /path/to/vault --rules      # Show auto-approval rules
"""

import sys
import os
import json
import argparse
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple


class ApprovalManager:
    """Manage human-in-the-loop approvals"""
    
    # Auto-approval rules
    DEFAULT_RULES = {
        'email_replies': {
            'enabled': True,
            'max_recipients': 1,
            'known_contacts_only': True
        },
        'payments': {
            'enabled': False,  # Never auto-approve payments by default
            'max_amount': 0,
            'existing_vendors_only': True
        },
        'social_posts': {
            'enabled': True,
            'platforms': ['LinkedIn'],
            'require_review': True
        },
        'file_operations': {
            'enabled': True,
            'allow_delete': False,
            'allow_move': True
        }
    }
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs_folder = self.vault_path / 'Logs'
        
        # Ensure folders exist
        for folder in [self.pending_approval, self.approved, self.rejected, 
                       self.done, self.logs_folder]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Load rules
        self.rules = self._load_rules()
    
    def _load_rules(self) -> dict:
        """Load auto-approval rules"""
        rules_file = self.vault_path / '.approval_rules.json'
        
        if rules_file.exists():
            try:
                with open(rules_file, 'r') as f:
                    rules = json.load(f)
                    # Merge with defaults
                    return {**self.DEFAULT_RULES, **rules}
            except:
                pass
        
        return self.DEFAULT_RULES.copy()
    
    def _save_rules(self):
        """Save auto-approval rules"""
        rules_file = self.vault_path / '.approval_rules.json'
        
        with open(rules_file, 'w') as f:
            json.dump(self.rules, f, indent=2)
    
    def _load_approval_file(self, file_path: Path) -> dict:
        """Load approval file and parse frontmatter"""
        if not file_path.exists():
            return {}
        
        try:
            content = file_path.read_text()
            
            # Extract frontmatter
            if content.startswith('---'):
                end = content.find('---', 3)
                if end > 0:
                    frontmatter = content[4:end].strip()
                    data = {}
                    for line in frontmatter.split('\n'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            data[key.strip()] = value.strip()
                    return data
        except:
            pass
        
        return {}
    
    def _log_approval(self, action: str, file_name: str, details: dict):
        """Log approval action"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'file': file_name,
            'details': details
        }
        
        log_file = self.logs_folder / f'approvals_{datetime.now().strftime("%Y-%m-%d")}.json'
        
        logs = []
        if log_file.exists():
            try:
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            except:
                logs = []
        
        logs.append(log_entry)
        
        with open(log_file, 'w') as f:
            json.dump(logs, f, indent=2)
    
    def list_pending(self) -> List[dict]:
        """List all pending approvals"""
        pending = []
        
        if not self.pending_approval.exists():
            return pending
        
        for i, file_path in enumerate(sorted(self.pending_approval.iterdir()), 1):
            if file_path.is_file() and file_path.suffix == '.md':
                frontmatter = self._load_approval_file(file_path)
                
                pending.append({
                    'id': i,
                    'file': file_path.name,
                    'path': file_path,
                    'type': frontmatter.get('type', 'unknown'),
                    'action': frontmatter.get('action', 'unknown'),
                    'created': frontmatter.get('created', 'unknown'),
                    'priority': frontmatter.get('priority', 'normal')
                })
        
        return pending
    
    def approve(self, file_id: int) -> Tuple[bool, str]:
        """
        Approve a pending item.
        
        Args:
            file_id: ID of the item to approve
            
        Returns:
            Tuple of (success, message)
        """
        pending = self.list_pending()
        
        # Find the item
        item = None
        for p in pending:
            if p['id'] == file_id:
                item = p
                break
        
        if not item:
            return False, f"Item #{file_id} not found"
        
        try:
            # Move to Approved folder
            dest = self.approved / item['file']
            shutil.move(str(item['path']), str(dest))
            
            # Log the approval
            self._log_approval('approve', item['file'], {'id': file_id})
            
            return True, f"✅ Approved: {item['file']}"
            
        except Exception as e:
            return False, f"❌ Error approving: {e}"
    
    def reject(self, file_id: int, reason: str = None) -> Tuple[bool, str]:
        """
        Reject a pending item.
        
        Args:
            file_id: ID of the item to reject
            reason: Optional reason for rejection
            
        Returns:
            Tuple of (success, message)
        """
        pending = self.list_pending()
        
        # Find the item
        item = None
        for p in pending:
            if p['id'] == file_id:
                item = p
                break
        
        if not item:
            return False, f"Item #{file_id} not found"
        
        try:
            # Add rejection reason to file
            content = item['path'].read_text()
            if reason:
                content += f"\n\n---\n## Rejected\n**Reason**: {reason}\n**Date**: {datetime.now().isoformat()}\n"
                item['path'].write_text(content)
            
            # Move to Rejected folder
            dest = self.rejected / item['file']
            shutil.move(str(item['path']), str(dest))
            
            # Log the rejection
            self._log_approval('reject', item['file'], {'id': file_id, 'reason': reason})
            
            return True, f"✅ Rejected: {item['file']}"
            
        except Exception as e:
            return False, f"❌ Error rejecting: {e}"
    
    def approve_all_safe(self) -> Tuple[int, int]:
        """
        Auto-approve all items that match safe rules.
        
        Returns:
            Tuple of (approved_count, skipped_count)
        """
        pending = self.list_pending()
        approved = 0
        skipped = 0
        
        for item in pending:
            if self._is_safe_to_approve(item):
                success, _ = self.approve(item['id'])
                if success:
                    approved += 1
                else:
                    skipped += 1
            else:
                skipped += 1
        
        return approved, skipped
    
    def _is_safe_to_approve(self, item: dict) -> bool:
        """
        Check if an item is safe to auto-approve.
        
        Args:
            item: Approval item dict
            
        Returns:
            True if safe to auto-approve
        """
        action_type = item.get('action', '').lower()
        
        # Check rules by type
        if 'email' in action_type:
            return self.rules.get('email_replies', {}).get('enabled', False)
        
        if 'payment' in action_type:
            return False  # Never auto-approve payments
        
        if 'linkedin' in action_type or 'post' in action_type:
            return self.rules.get('social_posts', {}).get('enabled', False)
        
        if 'file' in action_type:
            return self.rules.get('file_operations', {}).get('enabled', False)
        
        return False
    
    def set_rule(self, rule_name: str, value: dict):
        """
        Set an auto-approval rule.
        
        Args:
            rule_name: Name of the rule
            value: Rule configuration dict
        """
        if rule_name in self.rules:
            self.rules[rule_name].update(value)
        else:
            self.rules[rule_name] = value
        
        self._save_rules()
    
    def get_approval_stats(self) -> dict:
        """Get approval statistics"""
        stats = {
            'pending': len(self.list_pending()),
            'approved_today': 0,
            'rejected_today': 0,
            'total_pending_value': 0
        }
        
        # Count today's approvals
        log_file = self.logs_folder / f'approvals_{datetime.now().strftime("%Y-%m-%d")}.json'
        if log_file.exists():
            try:
                with open(log_file, 'r') as f:
                    logs = json.load(f)
                    for log in logs:
                        if log.get('action') == 'approve':
                            stats['approved_today'] += 1
                        elif log.get('action') == 'reject':
                            stats['rejected_today'] += 1
            except:
                pass
        
        return stats


def format_approval_item(item: dict) -> str:
    """Format an approval item for display"""
    priority_icon = "🔴" if item.get('priority') == 'high' else "🟡"
    return f"  {priority_icon} #{item['id']}: {item['file']}"


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Approval Workflow Manager')
    parser.add_argument('vault_path', nargs='?', help='Path to Obsidian vault')
    parser.add_argument('--list', action='store_true', help='List pending approvals')
    parser.add_argument('--approve', type=int, metavar='ID', help='Approve item by ID')
    parser.add_argument('--reject', type=int, metavar='ID', help='Reject item by ID')
    parser.add_argument('--approve-all', action='store_true', help='Approve all safe items')
    parser.add_argument('--reason', type=str, help='Reason for rejection')
    parser.add_argument('--stats', action='store_true', help='Show approval statistics')
    parser.add_argument('--rules', action='store_true', help='Show auto-approval rules')
    parser.add_argument('--set-rule', nargs=2, metavar=('RULE', 'VALUE'), help='Set a rule')
    args = parser.parse_args()
    
    if not args.vault_path:
        args.vault_path = str(Path(__file__).parent.parent)
    
    manager = ApprovalManager(args.vault_path)
    
    if args.list:
        pending = manager.list_pending()
        
        if not pending:
            print("✅ No pending approvals")
        else:
            print(f"📋 Pending Approvals ({len(pending)} items):\n")
            for item in pending:
                print(format_approval_item(item))
                print(f"      Type: {item['type']}, Action: {item['action']}")
                print(f"      Created: {item['created']}")
                print()
    
    elif args.approve:
        success, message = manager.approve(args.approve)
        print(message)
    
    elif args.reject:
        success, message = manager.reject(args.reject, args.reason)
        print(message)
    
    elif args.approve_all:
        approved, skipped = manager.approve_all_safe()
        print(f"✅ Approved: {approved}, Skipped: {skipped}")
    
    elif args.stats:
        stats = manager.get_approval_stats()
        print("📊 Approval Statistics:\n")
        print(f"  Pending: {stats['pending']}")
        print(f"  Approved Today: {stats['approved_today']}")
        print(f"  Rejected Today: {stats['rejected_today']}")
    
    elif args.rules:
        print("📋 Auto-Approval Rules:\n")
        for rule_name, rule_config in manager.rules.items():
            enabled = rule_config.get('enabled', False)
            status = "✅" if enabled else "❌"
            print(f"  {status} {rule_name}: {json.dumps(rule_config, indent=4)}")
            print()
    
    elif args.set_rule:
        rule_name = args.set_rule[0]
        try:
            value = json.loads(args.set_rule[1])
            manager.set_rule(rule_name, value)
            print(f"✅ Rule '{rule_name}' updated")
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON value: {args.set_rule[1]}")
    
    else:
        parser.print_help()
        print("\nExamples:")
        print("  python approval_manager.py /vault --list")
        print("  python approval_manager.py /vault --approve 1")
        print("  python approval_manager.py /vault --reject 2 --reason 'Not needed'")
        print("  python approval_manager.py /vault --approve-all")
        print("  python approval_manager.py /vault --stats")
        print("  python approval_manager.py /vault --rules")


if __name__ == '__main__':
    main()
