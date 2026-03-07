#!/usr/bin/env python3
"""
qwen_skills.py - Qwen AI Employee Skills Interface

This module provides a unified interface for Qwen to execute all AI Employee skills.
It's designed to be called by Qwen Code to perform actions on behalf of the user.

Usage:
    python3 qwen_skills.py <skill_name> [parameters as JSON]
    
Example:
    python3 qwen_skills.py generate_plan '{"task": "Process all emails"}'
    python3 qwen_skills.py list_approvals
    python3 qwen_skills.py generate_briefing '{"briefing_type": "daily"}'
"""

import sys
import os
import json
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# Add scripts directory to path
scripts_dir = Path(__file__).parent / 'scripts'
sys.path.insert(0, str(scripts_dir))


class QwenSkills:
    """Skills interface for Qwen AI Employee"""
    
    def __init__(self, vault_path: str = None):
        if vault_path is None:
            # Default to AI_Employee_Vault (parent of scripts folder)
            self.vault_path = Path(__file__).parent.parent
        else:
            self.vault_path = Path(vault_path)
        
        self.scripts_dir = self.vault_path / 'scripts'
        self.mcp_dir = self.vault_path / 'mcp_servers'
        
        # Ensure key folders exist
        for folder in ['Needs_Action', 'Plans', 'Pending_Approval', 'Approved', 
                       'Done', 'Logs', 'Briefings', 'Posts', 'Inbox', 'Drop']:
            (self.vault_path / folder).mkdir(parents=True, exist_ok=True)
    
    # ==================== PERCEPTION SKILLS ====================
    
    def watch_gmail(self, check_interval: int = 120, run_once: bool = True) -> dict:
        """Monitor Gmail for new important emails"""
        cmd = ['python3', str(self.scripts_dir / 'gmail_watcher.py'), str(self.vault_path)]
        
        if run_once:
            # Just check once, don't run continuously
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                return {
                    'status': 'completed' if result.returncode == 0 else 'error',
                    'message': 'Gmail check completed',
                    'stdout': result.stdout[:500] if result.stdout else '',
                    'stderr': result.stderr[:500] if result.stderr else ''
                }
            except subprocess.TimeoutExpired:
                return {'status': 'timeout', 'message': 'Gmail check timed out'}
        else:
            # Would run continuously - not recommended for Qwen calls
            return {'status': 'info', 'message': 'Continuous mode not supported via Qwen. Use CLI directly.'}
    
    def watch_whatsapp(self, check_interval: int = 60, run_once: bool = True) -> dict:
        """Monitor WhatsApp for important keyword messages"""
        cmd = ['python3', str(self.scripts_dir / 'whatsapp_watcher.py'), str(self.vault_path)]
        
        if run_once:
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                return {
                    'status': 'completed' if result.returncode == 0 else 'error',
                    'message': 'WhatsApp check completed',
                    'stdout': result.stdout[:500] if result.stdout else '',
                    'stderr': result.stderr[:500] if result.stderr else ''
                }
            except subprocess.TimeoutExpired:
                return {'status': 'timeout', 'message': 'WhatsApp check timed out'}
        else:
            return {'status': 'info', 'message': 'Continuous mode not supported via Qwen. Use CLI directly.'}
    
    def watch_filesystem(self, check_interval: int = 30, run_once: bool = True) -> dict:
        """Monitor drop folder for new files"""
        cmd = ['python3', str(self.scripts_dir / 'filesystem_watcher.py'), str(self.vault_path)]
        
        if run_once:
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                return {
                    'status': 'completed' if result.returncode == 0 else 'error',
                    'message': 'File system check completed',
                    'stdout': result.stdout[:500] if result.stdout else '',
                    'stderr': result.stderr[:500] if result.stderr else ''
                }
            except subprocess.TimeoutExpired:
                return {'status': 'timeout', 'message': 'File system check timed out'}
        else:
            return {'status': 'info', 'message': 'Continuous mode not supported via Qwen. Use CLI directly.'}
    
    # ==================== COMMUNICATION SKILLS ====================
    
    def send_email(self, to: str, subject: str, body: str, 
                   html: bool = False, attachment_path: str = None) -> dict:
        """Send an email via Gmail API (requires approval for new recipients)"""
        # For safety, create approval request instead of sending directly
        return self.request_approval(
            action_type='email_send',
            action_details={
                'to': to,
                'subject': subject,
                'body': body,
                'html': html,
                'attachment_path': attachment_path
            },
            reason=f'Email to {to}: {subject}'
        )
    
    def create_email_draft(self, to: str, subject: str, body: str, 
                          html: bool = False) -> dict:
        """Create a draft email in Gmail"""
        # This would use the MCP server
        mcp_script = self.mcp_dir / 'email_mcp_server.py'
        
        if not mcp_script.exists():
            return {'status': 'error', 'message': 'Email MCP server not found'}
        
        # For now, create a draft file in Pending_Approval
        draft_file = self.vault_path / 'Pending_Approval' / f'EMAIL_DRAFT_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        
        content = f'''---
type: email_draft
to: {to}
subject: {subject}
created: {datetime.now().isoformat()}
status: pending_review
---

# 📧 Email Draft

## To: {to}
## Subject: {subject}

{body}

---
*Move to /Approved to send via MCP server*
'''
        
        draft_file.write_text(content)
        
        return {
            'status': 'success',
            'message': f'Email draft created: {draft_file.name}',
            'file': str(draft_file)
        }
    
    def post_to_linkedin(self, content: str, post_type: str = 'general',
                         image_path: str = None, schedule_time: str = None) -> dict:
        """Post content to LinkedIn (requires approval)"""
        cmd = ['python3', str(self.scripts_dir / 'linkedin_poster.py'), str(self.vault_path)]
        
        if schedule_time:
            cmd.extend(['--schedule', schedule_time])
        else:
            # Create approval request
            cmd.append('--post')
            if post_type:
                cmd.extend(['--type', post_type])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return {
                'status': 'completed' if result.returncode == 0 else 'error',
                'message': 'LinkedIn post created',
                'output': result.stdout[:1000] if result.stdout else ''
            }
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'message': 'LinkedIn post timed out'}
    
    def draft_linkedin_post(self, post_type: str = 'weekly_update',
                           custom_data: dict = None) -> dict:
        """Create a draft LinkedIn post for review"""
        cmd = ['python3', str(self.scripts_dir / 'linkedin_poster.py'), 
               str(self.vault_path), '--draft']
        
        if post_type:
            cmd.extend(['--type', post_type])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return {
                'status': 'completed' if result.returncode == 0 else 'error',
                'message': 'LinkedIn draft created',
                'output': result.stdout[:1000] if result.stdout else ''
            }
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'message': 'LinkedIn draft timed out'}
    
    def draft_reply(self, original_message: str, reply_type: str = 'email',
                   tone: str = 'professional', key_points: list = None) -> dict:
        """Draft a reply to an email or message"""
        # Use Claude to generate the reply
        reply_template = f'''
## Reply Draft ({tone} tone)

Hi [Name],

Thank you for your message.

[Response based on: {original_message[:200]}...]

{f"Key points addressed: {', '.join(key_points)}" if key_points else ""}

Please let me know if you have any questions.

Best regards,
[Your Name]
'''
        
        return {
            'status': 'success',
            'message': 'Reply draft generated',
            'draft': reply_template,
            'type': reply_type
        }
    
    # ==================== PLANNING SKILLS ====================
    
    def generate_plan(self, task: str, task_description: str = None, priority: str = 'medium',
                     estimated_time: str = '1 hour') -> dict:
        """Create a detailed step-by-step plan for a task"""
        # Support both 'task' and 'task_description' parameter names
        desc = task_description or task
        cmd = ['python3', str(self.scripts_dir / 'plan_generator.py'), 
               str(self.vault_path), '--task', desc]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            # Find the created plan file
            plans_folder = self.vault_path / 'Plans'
            plan_files = list(plans_folder.glob('PLAN_*.md')) if plans_folder.exists() else []
            
            return {
                'status': 'completed' if result.returncode == 0 else 'error',
                'message': f'Plan generated for: {desc[:50]}',
                'output': result.stdout[:2000] if result.stdout else '',
                'plan_files': [str(f) for f in plan_files[-3:]]  # Last 3 plans
            }
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'message': 'Plan generation timed out'}
    
    def generate_strategy(self, goal: str, current_state: str = None,
                         timeframe: str = None, constraints: list = None) -> dict:
        """Generate a business strategy for a goal"""
        task = f"Strategy: {goal}"
        if current_state:
            task += f" (Current: {current_state})"
        
        return self.generate_plan(task, priority='high', estimated_time=timeframe or '4 hours')
    
    # ==================== BUSINESS SKILLS ====================
    
    def generate_briefing(self, briefing_type: str = 'daily', 
                         date: str = None, 
                         include_financials: bool = True,
                         include_metrics: bool = True) -> dict:
        """Generate a CEO briefing (daily or weekly)"""
        cmd = ['python3', str(self.scripts_dir / 'briefing_generator.py'), 
               str(self.vault_path), '--type', briefing_type]
        
        if date:
            cmd.extend(['--date', date])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            # Find the created briefing file
            briefings_folder = self.vault_path / 'Briefings'
            briefing_files = list(briefings_folder.glob('*.md')) if briefings_folder.exists() else []
            
            return {
                'status': 'completed' if result.returncode == 0 else 'error',
                'message': f'{briefing_type.title()} briefing generated',
                'output': result.stdout[:1000] if result.stdout else '',
                'briefing_file': str(briefing_files[-1]) if briefing_files else None
            }
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'message': 'Briefing generation timed out'}
    
    def generate_daily_briefing(self) -> dict:
        """Generate today's daily CEO briefing"""
        return self.generate_briefing('daily')
    
    def generate_weekly_briefing(self) -> dict:
        """Generate this week's weekly CEO briefing"""
        return self.generate_briefing('weekly')
    
    def analyze_transactions(self, start_date: str = None, end_date: str = None,
                            categories: list = None) -> dict:
        """Analyze accounting transactions for insights"""
        # This is done via the briefing generator
        return self.generate_briefing('weekly', include_financials=True)
    
    def audit_subscriptions(self, threshold_days: int = 30,
                           threshold_increase: int = 20) -> dict:
        """Review and flag subscriptions for cancellation"""
        # This is done via the briefing generator
        return self.generate_briefing('weekly', include_financials=True)
    
    # ==================== WORKFLOW SKILLS ====================
    
    def request_approval(self, action_type: str, action_details: dict,
                        reason: str, deadline: str = None) -> dict:
        """Create an approval request for human review"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'APPROVAL_{action_type}_{timestamp}.md'
        approval_file = self.vault_path / 'Pending_Approval' / filename
        
        # Format action details
        details_str = '\n'.join([f'- **{k}**: {v}' for k, v in action_details.items()])
        
        content = f'''---
type: approval_request
action: {action_type}
created: {datetime.now().isoformat()}
status: pending
---

# 🔔 Approval Required: {action_type.replace('_', ' ').title()}

**Reason**: {reason}
**Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{f'**Deadline**: {deadline}' if deadline else ''}

## Details
{details_str}

---

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder with a comment.

---
*Created by Qwen AI Employee*
'''
        
        approval_file.write_text(content)
        
        return {
            'status': 'success',
            'message': f'Approval request created: {filename}',
            'file': str(approval_file),
            'action_type': action_type
        }
    
    def process_approval(self, file_id: int, action: str = 'approve',
                        reason: str = None) -> dict:
        """Process an approval (approve or reject)"""
        cmd = ['python3', str(self.scripts_dir / 'approval_manager.py'), 
               str(self.vault_path)]
        
        if action == 'approve':
            cmd.extend(['--approve', str(file_id)])
        elif action == 'reject':
            cmd.extend(['--reject', str(file_id)])
            if reason:
                cmd.extend(['--reason', reason])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return {
                'status': 'completed' if result.returncode == 0 else 'error',
                'message': result.stdout.strip() if result.stdout else 'Approval processed',
                'output': result.stdout[:500] if result.stdout else ''
            }
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'message': 'Approval processing timed out'}
    
    def list_approvals(self) -> dict:
        """List all pending approvals"""
        cmd = ['python3', str(self.scripts_dir / 'approval_manager.py'), 
               str(self.vault_path), '--list']
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            # Also get the list programmatically
            pending = []
            pending_folder = self.vault_path / 'Pending_Approval'
            if pending_folder.exists():
                for f in pending_folder.iterdir():
                    if f.is_file() and f.suffix == '.md':
                        pending.append(f.name)
            
            return {
                'status': 'success',
                'count': len(pending),
                'pending_files': pending,
                'output': result.stdout[:2000] if result.stdout else ''
            }
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'message': 'List approvals timed out'}
    
    def manage_files(self, source_file: str, source_folder: str,
                    destination_folder: str) -> dict:
        """Move files between workflow folders"""
        source = self.vault_path / source_folder / source_file
        dest = self.vault_path / destination_folder / source_file
        
        if not source.exists():
            return {'status': 'error', 'message': f'Source file not found: {source}'}
        
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            source.rename(dest)
            
            return {
                'status': 'success',
                'message': f'Moved {source_file} from {source_folder} to {destination_folder}',
                'source': str(source),
                'destination': str(dest)
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def orchestrate_workflow(self, check_interval: int = 60,
                            enable_watchers: bool = True,
                            enable_claude: bool = True) -> dict:
        """Run the main orchestration loop"""
        cmd = ['python3', str(self.scripts_dir / 'orchestrator.py'), str(self.vault_path)]
        
        # Just do one iteration, not continuous
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return {
                'status': 'completed' if result.returncode == 0 else 'error',
                'message': 'Orchestration cycle completed',
                'output': result.stdout[:1000] if result.stdout else ''
            }
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'message': 'Orchestration timed out'}
    
    # ==================== UTILITY SKILLS ====================
    
    def get_dashboard_status(self) -> dict:
        """Get current dashboard status"""
        dashboard_file = self.vault_path / 'Dashboard.md'
        
        if not dashboard_file.exists():
            return {'status': 'error', 'message': 'Dashboard not found'}
        
        # Count items in each folder
        status = {
            'needs_action': len(list((self.vault_path / 'Needs_Action').glob('*.md'))) if (self.vault_path / 'Needs_Action').exists() else 0,
            'pending_approval': len(list((self.vault_path / 'Pending_Approval').glob('*.md'))) if (self.vault_path / 'Pending_Approval').exists() else 0,
            'plans': len(list((self.vault_path / 'Plans').glob('*.md'))) if (self.vault_path / 'Plans').exists() else 0,
            'done_today': 0
        }
        
        # Count today's done items
        done_folder = self.vault_path / 'Done'
        if done_folder.exists():
            today = datetime.now().strftime('%Y-%m-%d')
            for f in done_folder.iterdir():
                if f.is_file():
                    try:
                        mtime = datetime.fromtimestamp(f.stat().st_mtime)
                        if mtime.strftime('%Y-%m-%d') == today:
                            status['done_today'] += 1
                    except:
                        pass
        
        return {
            'status': 'success',
            'dashboard': str(dashboard_file),
            **status
        }
    
    def get_skill_info(self) -> dict:
        """Get information about available skills"""
        skills = {
            'perception': ['watch_gmail', 'watch_whatsapp', 'watch_filesystem'],
            'communication': ['send_email', 'create_email_draft', 'post_to_linkedin', 'draft_linkedin_post', 'draft_reply'],
            'planning': ['generate_plan', 'generate_strategy'],
            'business': ['generate_briefing', 'generate_daily_briefing', 'generate_weekly_briefing', 'analyze_transactions', 'audit_subscriptions'],
            'workflow': ['request_approval', 'process_approval', 'list_approvals', 'manage_files', 'orchestrate_workflow'],
            'utility': ['get_dashboard_status', 'get_skill_info']
        }
        
        return {
            'status': 'success',
            'total_skills': sum(len(s) for s in skills.values()),
            'categories': skills
        }


def main():
    """Main entry point for Qwen skills"""
    if len(sys.argv) < 2:
        print("Usage: python3 qwen_skills.py <skill_name> [parameters as JSON]")
        print("\nAvailable skills:")
        
        skills = QwenSkills()
        info = skills.get_skill_info()
        for category, skill_list in info['categories'].items():
            print(f"\n  {category.upper()}:")
            for skill in skill_list:
                print(f"    - {skill}")
        sys.exit(1)
    
    skill_name = sys.argv[1]
    
    # Parse parameters
    params = {}
    if len(sys.argv) > 2:
        try:
            params = json.loads(sys.argv[2])
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON parameters: {sys.argv[2]}")
            sys.exit(1)
    
    # Create skills interface
    skills = QwenSkills()
    
    # Check if skill exists
    if not hasattr(skills, skill_name):
        print(f"Error: Unknown skill '{skill_name}'")
        print("\nAvailable skills:")
        info = skills.get_skill_info()
        for category, skill_list in info['categories'].items():
            for skill in skill_list:
                print(f"  - {skill}")
        sys.exit(1)
    
    # Execute skill
    print(f"🚀 Executing skill: {skill_name}")
    print(f"📁 Vault: {skills.vault_path}")
    print(f"📝 Parameters: {params}")
    print()
    
    # Call the skill method
    method = getattr(skills, skill_name)
    result = method(**params)
    
    # Output result
    print("=" * 60)
    print("RESULT:")
    print("=" * 60)
    print(json.dumps(result, indent=2, default=str))
    
    # Success includes 'success', 'completed', and 'pass' statuses
    return 0 if result.get('status') in ['success', 'completed', 'pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
