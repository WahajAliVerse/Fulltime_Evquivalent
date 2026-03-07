#!/usr/bin/env python3
"""
briefing_generator.py - Generate CEO Briefings

This script generates daily and weekly CEO briefings by analyzing:
- Completed tasks in /Done folder
- Business goals and metrics
- Accounting transactions
- Pending items and bottlenecks

Usage:
    python briefing_generator.py /path/to/vault --type daily
    python briefing_generator.py /path/to/vault --type weekly

Schedule with cron:
    # Daily briefing at 7 AM
    0 7 * * * cd /path/to/vault && python3 scripts/briefing_generator.py /path/to/vault --type daily
    
    # Weekly briefing Monday 7 AM
    0 7 * * 1 cd /path/to/vault && python3 scripts/briefing_generator.py /path/to/vault --type weekly
"""

import sys
import os
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import re

# Add scripts to path
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))


class BriefingGenerator:
    """Generate CEO briefings from vault data"""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.done_folder = self.vault_path / 'Done'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.briefings_folder = self.vault_path / 'Briefings'
        self.accounting_folder = self.vault_path / 'Accounting'
        self.logs_folder = self.vault_path / 'Logs'
        
        # Ensure briefings folder exists
        self.briefings_folder.mkdir(parents=True, exist_ok=True)
        
        # Load business goals
        self.business_goals = self._load_business_goals()
        
        # Load company handbook
        self.handbook = self._load_handbook()
    
    def _load_markdown_frontmatter(self, file_path: Path) -> dict:
        """Load frontmatter from a markdown file"""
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
        except Exception as e:
            pass
        
        return {}
    
    def _load_business_goals(self) -> dict:
        """Load business goals from file"""
        file_path = self.vault_path / 'Business_Goals.md'
        return self._load_markdown_frontmatter(file_path)
    
    def _load_handbook(self) -> dict:
        """Load company handbook"""
        file_path = self.vault_path / 'Company_Handbook.md'
        if file_path.exists():
            return {'exists': True}
        return {'exists': False}
    
    def _count_completed_tasks(self, start_date: datetime, end_date: datetime) -> int:
        """Count tasks completed in date range"""
        count = 0
        
        if not self.done_folder.exists():
            return count
        
        try:
            for file_path in self.done_folder.iterdir():
                if file_path.is_file():
                    try:
                        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if start_date <= mtime <= end_date:
                            count += 1
                    except:
                        pass
        except:
            pass
        
        return count
    
    def _get_completed_tasks_details(self, start_date: datetime, end_date: datetime) -> List[dict]:
        """Get details of completed tasks in date range"""
        tasks = []
        
        if not self.done_folder.exists():
            return tasks
        
        try:
            for file_path in self.done_folder.iterdir():
                if file_path.is_file() and file_path.suffix == '.md':
                    try:
                        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if start_date <= mtime <= end_date:
                            frontmatter = self._load_markdown_frontmatter(file_path)
                            tasks.append({
                                'file': file_path.name,
                                'type': frontmatter.get('type', 'unknown'),
                                'completed_at': mtime
                            })
                    except:
                        pass
        except:
            pass
        
        return tasks
    
    def _analyze_transactions(self, start_date: datetime, end_date: datetime) -> dict:
        """Analyze accounting transactions in date range"""
        result = {
            'total_revenue': 0,
            'total_expenses': 0,
            'transaction_count': 0,
            'subscriptions': []
        }
        
        # Subscription patterns to detect
        subscription_patterns = {
            'netflix': 'Netflix',
            'spotify': 'Spotify',
            'adobe': 'Adobe Creative Cloud',
            'notion': 'Notion',
            'slack': 'Slack',
            'github': 'GitHub',
            'aws': 'Amazon Web Services',
            'google': 'Google Services',
            'microsoft': 'Microsoft 365'
        }
        
        if not self.accounting_folder.exists():
            return result
        
        try:
            for file_path in self.accounting_folder.iterdir():
                if file_path.suffix == '.md':
                    content = file_path.read_text()
                    
                    # Look for transaction amounts
                    for line in content.split('\n'):
                        # Match patterns like "amount: 100.00" or "$100.00"
                        amount_match = re.search(r'\$?(\d+\.?\d*)', line)
                        if amount_match:
                            amount = float(amount_match.group(1))
                            
                            # Determine if revenue or expense
                            if 'revenue' in line.lower() or 'income' in line.lower() or 'payment received' in line.lower():
                                result['total_revenue'] += amount
                            elif 'expense' in line.lower() or 'payment' in line.lower() or 'subscription' in line.lower():
                                result['total_expenses'] += amount
                                
                                # Check for subscriptions
                                for pattern, name in subscription_patterns.items():
                                    if pattern in line.lower():
                                        result['subscriptions'].append({
                                            'name': name,
                                            'amount': amount,
                                            'date': file_path.stat().st_mtime
                                        })
                            
                            result['transaction_count'] += 1
        except:
            pass
        
        return result
    
    def _get_pending_items(self) -> List[dict]:
        """Get list of pending items"""
        pending = []
        
        for folder, item_type in [(self.needs_action, 'needs_action'), 
                                   (self.pending_approval, 'pending_approval')]:
            if folder.exists():
                try:
                    for file_path in folder.iterdir():
                        if file_path.is_file() and file_path.suffix == '.md':
                            frontmatter = self._load_markdown_frontmatter(file_path)
                            pending.append({
                                'file': file_path.name,
                                'type': frontmatter.get('type', item_type),
                                'priority': frontmatter.get('priority', 'normal'),
                                'created': frontmatter.get('received', frontmatter.get('created', 'unknown'))
                            })
                except:
                    pass
        
        return pending
    
    def _identify_bottlenecks(self, tasks: List[dict]) -> List[dict]:
        """Identify potential bottlenecks from task data"""
        bottlenecks = []
        
        # Group tasks by type
        by_type = {}
        for task in tasks:
            task_type = task.get('type', 'unknown')
            if task_type not in by_type:
                by_type[task_type] = 0
            by_type[task_type] += 1
        
        # Check for unusual patterns
        for task_type, count in by_type.items():
            if count > 10:  # More than 10 tasks of same type might indicate bottleneck
                bottlenecks.append({
                    'type': task_type,
                    'count': count,
                    'issue': f'High volume of {task_type} tasks'
                })
        
        return bottlenecks
    
    def _generate_proactive_suggestions(self, transactions: dict, pending: List[dict]) -> List[str]:
        """Generate proactive suggestions based on data"""
        suggestions = []
        
        # Subscription analysis
        if transactions['subscriptions']:
            total_subs = sum(s['amount'] for s in transactions['subscriptions'])
            if total_subs > 100:
                suggestions.append(f"Review subscriptions totaling ${total_subs:.2f}/month for potential savings")
        
        # Pending approvals
        pending_approvals = [p for p in pending if p['type'] == 'approval_request']
        if len(pending_approvals) > 5:
            suggestions.append(f"{len(pending_approvals)} pending approvals need attention")
        
        # Revenue vs target
        goals = self.business_goals
        if goals:
            monthly_goal = float(goals.get('Monthly Goal', '10000').replace('$', '').replace(',', ''))
            if transactions['total_revenue'] < monthly_goal * 0.25:  # Less than 25% of goal
                suggestions.append(f"Revenue ${transactions['total_revenue']:.2f} is below target. Consider outreach.")
        
        return suggestions
    
    def _trigger_claude_for_briefing(self, briefing_content: str, briefing_file: Path) -> str:
        """Trigger Claude to enhance the briefing"""
        try:
            prompt = f'''You are the AI Employee assistant. Review and enhance this CEO Briefing draft.

The briefing has been auto-generated from business data. Please:
1. Improve the executive summary to be more insightful
2. Add any patterns or insights you notice
3. Ensure the tone is professional and actionable
4. Format for clarity and readability

Briefing content:
{briefing_content[:5000]}  # Limit context

Return the enhanced briefing content (just the markdown, no additional commentary).'''
            
            result = subprocess.run(
                ['claude', '--prompt', prompt],
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
            
        except Exception as e:
            pass
        
        return briefing_content
    
    def generate_daily_briefing(self, date: datetime = None) -> Path:
        """
        Generate a daily CEO briefing.
        
        Args:
            date: Date for briefing (default: today)
            
        Returns:
            Path to generated briefing file
        """
        if date is None:
            date = datetime.now()
        
        # Date range for this briefing
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Gather data
        completed_count = self._count_completed_tasks(start_date, end_date)
        completed_tasks = self._get_completed_tasks_details(start_date, end_date)
        transactions = self._analyze_transactions(start_date, end_date)
        pending = self._get_pending_items()
        suggestions = self._generate_proactive_suggestions(transactions, pending)
        
        # Generate content
        day_name = date.strftime('%A')
        
        content = f'''---
generated: {datetime.now().isoformat()}
period: {start_date.strftime('%Y-%m-%d')}
type: daily_briefing
---

# 📋 {day_name} Morning CEO Briefing

**Date**: {date.strftime('%B %d, %Y')}  
**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📊 Executive Summary

{self._generate_executive_summary(completed_count, transactions, pending)}

---

## ✅ Completed Tasks

**Total**: {completed_count} tasks completed

{self._format_completed_tasks(completed_tasks)}

---

## 💰 Financial Summary

| Metric | Amount |
|--------|--------|
| Revenue | ${transactions['total_revenue']:.2f} |
| Expenses | ${transactions['total_expenses']:.2f} |
| Net | ${transactions['total_revenue'] - transactions['total_expenses']:.2f} |
| Transactions | {transactions['transaction_count']} |

---

## ⏳ Pending Items

**Needs Action**: {len([p for p in pending if p['type'] == 'needs_action'])}  
**Pending Approval**: {len([p for p in pending if p['type'] == 'pending_approval'])}

{self._format_pending_items(pending[:10])}

---

## 💡 Proactive Suggestions

{self._format_suggestions(suggestions)}

---

## 📈 Key Metrics

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| Daily Tasks | 10 | {completed_count} | {'✅' if completed_count >= 10 else '⚠️'} |
| Response Time | < 24h | - | - |
| Revenue MTD | ${self._get_monthly_goal():,.2f} | ${transactions['total_revenue']:.2f} | {'✅' if transactions['total_revenue'] > self._get_monthly_goal() * 0.5 else '⚠️'} |

---

*Generated by AI Employee v0.2 (Silver Tier)*
'''
        
        # Write briefing
        filename = f'{date.strftime("%Y-%m-%d")}_{day_name}_Briefing.md'
        briefing_file = self.briefings_folder / filename
        briefing_file.write_text(content)
        
        return briefing_file
    
    def generate_weekly_briefing(self, end_date: datetime = None) -> Path:
        """
        Generate a weekly CEO briefing.
        
        Args:
            end_date: End date for briefing period (default: today)
            
        Returns:
            Path to generated briefing file
        """
        if end_date is None:
            end_date = datetime.now()
        
        # Calculate start of week (Monday)
        start_date = end_date - timedelta(days=end_date.weekday())
        start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Gather data
        completed_count = self._count_completed_tasks(start_date, end_date)
        completed_tasks = self._get_completed_tasks_details(start_date, end_date)
        transactions = self._analyze_transactions(start_date, end_date)
        pending = self._get_pending_items()
        bottlenecks = self._identify_bottlenecks(completed_tasks)
        suggestions = self._generate_proactive_suggestions(transactions, pending)
        
        # Generate content
        week_number = end_date.isocalendar()[1]
        
        content = f'''---
generated: {datetime.now().isoformat()}
period_start: {start_date.strftime('%Y-%m-%d')}
period_end: {end_date.strftime('%Y-%m-%d')}
type: weekly_briefing
week: {week_number}
---

# 📊 Week {week_number} CEO Briefing

**Period**: {start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}  
**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📈 Executive Summary

{self._generate_executive_summary(completed_count, transactions, pending, weekly=True)}

---

## ✅ Completed This Week

**Total**: {completed_count} tasks completed

### By Type
{self._format_tasks_by_type(completed_tasks)}

### Notable Completions
{self._format_notable_completions(completed_tasks[:10])}

---

## 💰 Weekly Financial Summary

| Metric | Amount |
|--------|--------|
| Revenue | ${transactions['total_revenue']:.2f} |
| Expenses | ${transactions['total_expenses']:.2f} |
| Net | ${transactions['total_revenue'] - transactions['total_expenses']:.2f} |
| Transactions | {transactions['transaction_count']} |

### Subscription Costs Detected
{self._format_subscriptions(transactions['subscriptions'])}

---

## 🚨 Bottlenecks Identified

{self._format_bottlenecks(bottlenecks)}

---

## ⏳ Current Pending Items

**Total Pending**: {len(pending)}

{self._format_pending_items(pending[:15])}

---

## 💡 Proactive Suggestions & Recommendations

{self._format_suggestions(suggestions)}

---

## 📈 Weekly Metrics vs Targets

| Metric | Weekly Target | Actual | Status |
|--------|--------------|--------|--------|
| Tasks Completed | 50 | {completed_count} | {'✅' if completed_count >= 50 else '⚠️'} |
| Revenue | $2,500 | ${transactions['total_revenue']:.2f} | {'✅' if transactions['total_revenue'] >= 2500 else '⚠️'} |
| Pending Items | < 10 | {len(pending)} | {'✅' if len(pending) < 10 else '⚠️'} |

---

## 📅 Looking Ahead

### Upcoming Deadlines This Week
<!-- AI Employee: Add any known deadlines from Business_Goals.md -->

### Focus Areas
1. Clear pending approvals
2. Address identified bottlenecks
3. Review subscription costs

---

*Generated by AI Employee v0.2 (Silver Tier)*
'''
        
        # Write briefing
        filename = f'Week_{week_number}_{end_date.strftime("%Y-%m-%d")}_Briefing.md'
        briefing_file = self.briefings_folder / filename
        briefing_file.write_text(content)
        
        return briefing_file
    
    def _generate_executive_summary(self, completed: int, transactions: dict, 
                                    pending: List[dict], weekly: bool = False) -> str:
        """Generate executive summary text"""
        summaries = []
        
        # Task summary
        if completed > 0:
            summaries.append(f"Productive period with {completed} tasks completed.")
        else:
            summaries.append("No tasks completed in this period.")
        
        # Revenue summary
        if transactions['total_revenue'] > 0:
            summaries.append(f"Revenue of ${transactions['total_revenue']:.2f} recorded.")
        
        # Pending summary
        high_priority = len([p for p in pending if p.get('priority') == 'high'])
        if high_priority > 0:
            summaries.append(f"⚠️ {high_priority} high-priority items need attention.")
        
        if not summaries:
            return "Quiet period. No significant activity detected."
        
        return " ".join(summaries)
    
    def _get_monthly_goal(self) -> float:
        """Get monthly revenue goal"""
        try:
            goal = self.business_goals.get('Monthly Goal', '$10,000')
            return float(goal.replace('$', '').replace(',', ''))
        except:
            return 10000.0
    
    def _format_completed_tasks(self, tasks: List[dict]) -> str:
        """Format completed tasks for briefing"""
        if not tasks:
            return "*No tasks completed in this period.*"
        
        lines = []
        by_type = {}
        for task in tasks:
            task_type = task.get('type', 'unknown')
            if task_type not in by_type:
                by_type[task_type] = []
            by_type[task_type].append(task)
        
        for task_type, type_tasks in by_type.items():
            lines.append(f"### {task_type.replace('_', ' ').title()}")
            for task in type_tasks[:5]:  # Show max 5 per type
                lines.append(f"- {task['file']}")
            if len(type_tasks) > 5:
                lines.append(f"- ... and {len(type_tasks) - 5} more")
        
        return '\n'.join(lines)
    
    def _format_tasks_by_type(self, tasks: List[dict]) -> str:
        """Format tasks grouped by type"""
        by_type = {}
        for task in tasks:
            task_type = task.get('type', 'unknown')
            if task_type not in by_type:
                by_type[task_type] = 0
            by_type[task_type] += 1
        
        lines = []
        for task_type, count in sorted(by_type.items(), key=lambda x: -x[1]):
            lines.append(f"- **{task_type.replace('_', ' ').title()}**: {count}")
        
        return '\n'.join(lines) if lines else "*No tasks to categorize.*"
    
    def _format_notable_completions(self, tasks: List[dict]) -> str:
        """Format notable task completions"""
        if not tasks:
            return "*No notable completions.*"
        
        lines = []
        for task in tasks:
            lines.append(f"- ✅ {task['file']}")
        
        return '\n'.join(lines)
    
    def _format_subscriptions(self, subscriptions: List[dict]) -> str:
        """Format subscription costs"""
        if not subscriptions:
            return "*No subscription costs detected.*"
        
        lines = []
        total = 0
        for sub in subscriptions:
            lines.append(f"- {sub['name']}: ${sub['amount']:.2f}")
            total += sub['amount']
        
        lines.append(f"\n**Total Monthly**: ${total:.2f}")
        
        return '\n'.join(lines)
    
    def _format_pending_items(self, items: List[dict]) -> str:
        """Format pending items"""
        if not items:
            return "*No pending items.*"
        
        lines = []
        for item in items:
            priority_icon = "🔴" if item.get('priority') == 'high' else "🟡"
            lines.append(f"- {priority_icon} {item['file']} ({item['type']})")
        
        return '\n'.join(lines)
    
    def _format_bottlenecks(self, bottlenecks: List[dict]) -> str:
        """Format bottlenecks"""
        if not bottlenecks:
            return "*No significant bottlenecks identified.*"
        
        lines = []
        for bottleneck in bottlenecks:
            lines.append(f"- ⚠️ {bottleneck['issue']} ({bottleneck['count']} items)")
        
        return '\n'.join(lines)
    
    def _format_suggestions(self, suggestions: List[str]) -> str:
        """Format suggestions"""
        if not suggestions:
            return "*No specific suggestions at this time.*"
        
        lines = []
        for suggestion in suggestions:
            lines.append(f"- [ ] {suggestion}")
        
        return '\n'.join(lines)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Generate CEO Briefings')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--type', choices=['daily', 'weekly'], default='daily',
                       help='Type of briefing to generate')
    parser.add_argument('--date', help='Date for briefing (YYYY-MM-DD, default: today)')
    parser.add_argument('--output', help='Output file path (default: auto-generated)')
    args = parser.parse_args()
    
    # Parse date
    if args.date:
        date = datetime.strptime(args.date, '%Y-%m-%d')
    else:
        date = datetime.now()
    
    # Create generator
    generator = BriefingGenerator(args.vault_path)
    
    # Generate briefing
    if args.type == 'daily':
        print(f"Generating daily briefing for {date.strftime('%Y-%m-%d')}...")
        briefing_file = generator.generate_daily_briefing(date)
    else:
        print(f"Generating weekly briefing ending {date.strftime('%Y-%m-%d')}...")
        briefing_file = generator.generate_weekly_briefing(date)
    
    print(f"✅ Briefing generated: {briefing_file}")
    print(f"   Location: {briefing_file.parent}")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
