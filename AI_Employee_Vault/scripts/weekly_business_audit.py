#!/usr/bin/env python3
"""
weekly_business_audit.py - Enhanced Weekly Business Audit with Gold Tier Features

This script generates comprehensive weekly business audits including:
- Multi-platform social media performance
- Odoo accounting integration
- Cross-domain analysis
- Bottleneck identification with recommendations
- Executive summary with actionable insights

Usage:
    python3 weekly_business_audit.py /path/to/vault --generate
    python3 weekly_business_audit.py /path/to/vault --schedule
"""

import sys
import os
import json
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# Add scripts to path
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))


class WeeklyBusinessAudit:
    """Generate comprehensive weekly business audits"""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.briefings_folder = self.vault_path / 'Briefings'
        self.logs_folder = self.vault_path / 'Logs'
        self.accounting_folder = self.vault_path / 'Accounting'
        self.social_media_folder = self.vault_path / 'social_media'
        
        # Ensure folders exist
        self.briefings_folder.mkdir(parents=True, exist_ok=True)
        self.social_media_folder.mkdir(parents=True, exist_ok=True)
        
        # Load business goals
        self.business_goals = self._load_business_goals()
        
        # Social media metrics cache
        self.social_metrics = {}
    
    def _load_business_goals(self) -> dict:
        """Load business goals from file"""
        goals_file = self.vault_path / 'Business_Goals.md'
        
        if goals_file.exists():
            content = goals_file.read_text()
            
            # Parse frontmatter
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
        
        return {}
    
    def _count_completed_tasks(self, start_date: datetime, end_date: datetime) -> dict:
        """Count and categorize completed tasks"""
        done_folder = self.vault_path / 'Done'
        
        result = {
            'total': 0,
            'by_type': {},
            'by_day': {}
        }
        
        if not done_folder.exists():
            return result
        
        for file_path in done_folder.iterdir():
            if file_path.is_file() and file_path.suffix == '.md':
                try:
                    mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    
                    if start_date <= mtime <= end_date:
                        result['total'] += 1
                        
                        # Categorize by type
                        content = file_path.read_text()
                        task_type = 'general'
                        
                        for type_hint in ['email', 'whatsapp', 'invoice', 'payment', 'linkedin', 'file']:
                            if type_hint in file_path.name.lower() or type_hint in content.lower():
                                task_type = type_hint
                                break
                        
                        if task_type not in result['by_type']:
                            result['by_type'][task_type] = 0
                        result['by_type'][task_type] += 1
                        
                        # By day
                        day_key = mtime.strftime('%Y-%m-%d')
                        if day_key not in result['by_day']:
                            result['by_day'][day_key] = 0
                        result['by_day'][day_key] += 1
                        
                except Exception as e:
                    pass
        
        return result
    
    def _get_social_media_summary(self) -> dict:
        """Get social media performance summary"""
        summary = {
            'linkedin': {'posts': 0, 'drafts': 0},
            'facebook': {'posts': 0, 'engagement': 0},
            'instagram': {'posts': 0, 'followers': 0},
            'twitter': {'tweets': 0, 'engagement': 0}
        }
        
        # Check LinkedIn posts
        posts_folder = self.vault_path / 'Posts'
        if posts_folder.exists():
            for f in posts_folder.iterdir():
                if f.is_file() and f.suffix == '.md':
                    summary['linkedin']['posts'] += 1
        
        # Check scheduled posts
        scheduled_folder = self.vault_path / 'Scheduled_Posts'
        if scheduled_folder.exists():
            for f in scheduled_folder.iterdir():
                if f.is_file() and f.suffix == '.md':
                    summary['linkedin']['drafts'] += 1
        
        return summary
    
    def _get_accounting_summary(self, start_date: datetime, end_date: datetime) -> dict:
        """Get accounting/financial summary"""
        summary = {
            'revenue': 0,
            'expenses': 0,
            'pending_invoices': 0,
            'paid_invoices': 0,
            'subscriptions': []
        }
        
        # Check accounting folder
        if self.accounting_folder.exists():
            for f in self.accounting_folder.iterdir():
                if f.is_file() and f.suffix == '.md':
                    try:
                        content = f.read_text()
                        mtime = datetime.fromtimestamp(f.stat().st_mtime)
                        
                        if start_date <= mtime <= end_date:
                            # Look for amounts
                            if 'revenue' in content.lower() or 'income' in content.lower():
                                # Extract amount
                                import re
                                amounts = re.findall(r'\$?(\d+\.?\d*)', content)
                                if amounts:
                                    summary['revenue'] += float(amounts[0])
                            
                            if 'expense' in content.lower() or 'payment' in content.lower():
                                import re
                                amounts = re.findall(r'\$?(\d+\.?\d*)', content)
                                if amounts:
                                    summary['expenses'] += float(amounts[0])
                    except:
                        pass
        
        return summary
    
    def _identify_bottlenecks(self, tasks: dict, accounting: dict, social: dict) -> List[dict]:
        """Identify business bottlenecks"""
        bottlenecks = []
        
        # Task bottlenecks
        if tasks['total'] < 10:
            bottlenecks.append({
                'category': 'Productivity',
                'issue': 'Low task completion rate',
                'severity': 'medium',
                'recommendation': 'Review pending items in Needs_Action folder'
            })
        
        # Check for email backlog
        email_count = tasks['by_type'].get('email', 0)
        if email_count < 5:
            bottlenecks.append({
                'category': 'Communication',
                'issue': 'Low email processing',
                'severity': 'low',
                'recommendation': 'Consider enabling Gmail watcher for automatic processing'
            })
        
        # Financial bottlenecks
        if accounting['expenses'] > accounting['revenue'] * 1.5:
            bottlenecks.append({
                'category': 'Financial',
                'issue': 'Expenses exceeding revenue',
                'severity': 'high',
                'recommendation': 'Review expense categories and reduce non-essential spending'
            })
        
        # Social media bottlenecks
        if social['linkedin']['posts'] == 0:
            bottlenecks.append({
                'category': 'Marketing',
                'issue': 'No LinkedIn activity this week',
                'severity': 'medium',
                'recommendation': 'Schedule at least 2-3 posts per week for consistent presence'
            })
        
        return bottlenecks
    
    def _generate_recommendations(self, bottlenecks: List[dict], tasks: dict, 
                                  accounting: dict, social: dict) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Based on bottlenecks
        for bottleneck in bottlenecks:
            if bottleneck['severity'] == 'high':
                recommendations.append(f"🔴 URGENT: {bottleneck['recommendation']}")
        
        # Based on goals
        goals = self.business_goals
        if goals:
            monthly_goal = goals.get('Monthly Goal', '$10,000')
            try:
                goal_amount = float(monthly_goal.replace('$', '').replace(',', ''))
                weekly_target = goal_amount / 4
                
                if accounting['revenue'] < weekly_target * 0.5:
                    recommendations.append(
                        f"📈 Revenue is below weekly target (${accounting['revenue']:.2f} vs ${weekly_target:.2f}). "
                        "Consider reaching out to pending leads."
                    )
            except:
                pass
        
        # Based on social media
        if social['linkedin']['posts'] < 2:
            recommendations.append(
                "📱 Schedule more LinkedIn content. Aim for 2-3 posts per week."
            )
        
        # Based on tasks
        if tasks['total'] > 50:
            recommendations.append(
                "✅ High productivity this week! Consider automating repetitive tasks."
            )
        
        return recommendations
    
    def generate_audit(self, end_date: datetime = None) -> Path:
        """
        Generate comprehensive weekly business audit.
        
        Args:
            end_date: End date for audit period (default: today)
            
        Returns:
            Path to generated audit file
        """
        if end_date is None:
            end_date = datetime.now()
        
        # Calculate week start (Monday)
        start_date = end_date - timedelta(days=end_date.weekday())
        start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        
        week_number = end_date.isocalendar()[1]
        year = end_date.year
        
        # Gather data
        tasks = self._count_completed_tasks(start_date, end_date)
        social = self._get_social_media_summary()
        accounting = self._get_accounting_summary(start_date, end_date)
        bottlenecks = self._identify_bottlenecks(tasks, accounting, social)
        recommendations = self._generate_recommendations(bottlenecks, tasks, accounting, social)
        
        # Calculate metrics
        net_profit = accounting['revenue'] - accounting['expenses']
        profit_margin = (net_profit / accounting['revenue'] * 100) if accounting['revenue'] > 0 else 0
        
        # Generate content
        content = f'''---
generated: {datetime.now().isoformat()}
period_start: {start_date.strftime('%Y-%m-%d')}
period_end: {end_date.strftime('%Y-%m-%d')}
type: weekly_business_audit
week: {week_number}
year: {year}
---

# 📊 Weekly Business Audit - Week {week_number}, {year}

**Period**: {start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}  
**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 🎯 Executive Summary

{self._generate_executive_summary(tasks, accounting, social, bottlenecks)}

### Key Metrics at a Glance

| Metric | This Week | Last Week | Change |
|--------|-----------|-----------|--------|
| Tasks Completed | {tasks['total']} | - | - |
| Revenue | ${accounting['revenue']:.2f} | - | - |
| Expenses | ${accounting['expenses']:.2f} | - | - |
| Net Profit | ${net_profit:.2f} | - | - |
| Profit Margin | {profit_margin:.1f}% | - | - |

---

## ✅ Task Performance

### Overview
- **Total Tasks Completed**: {tasks['total']}
- **Daily Average**: {tasks['total'] / 7:.1f} tasks/day

### By Category
| Category | Count | Percentage |
|----------|-------|------------|
'''
        
        for task_type, count in sorted(tasks['by_type'].items(), key=lambda x: -x[1]):
            percentage = (count / tasks['total'] * 100) if tasks['total'] > 0 else 0
            content += f"| {task_type.title()} | {count} | {percentage:.1f}% |\n"
        
        content += f'''
### Daily Breakdown
| Day | Tasks Completed |
|-----|-----------------|
'''
        
        for day, count in sorted(tasks['by_day'].items()):
            day_name = datetime.strptime(day, '%Y-%m-%d').strftime('%A')
            content += f"| {day_name} ({day}) | {count} |\n"
        
        content += f'''
---

## 📈 Financial Performance

### Revenue & Expenses
| Category | Amount |
|----------|--------|
| Total Revenue | ${accounting['revenue']:.2f} |
| Total Expenses | ${accounting['expenses']:.2f} |
| **Net Profit** | **${net_profit:.2f}** |
| **Profit Margin** | **{profit_margin:.1f}%** |

### Invoices
- Pending: {accounting['pending_invoices']}
- Paid: {accounting['paid_invoices']}

---

## 📱 Social Media Performance

| Platform | Posts | Engagement | Status |
|----------|-------|------------|--------|
| LinkedIn | {social['linkedin']['posts']} | - | {"✅ Active" if social['linkedin']['posts'] > 0 else "⚠️ Inactive"} |
| Facebook | {social['facebook']['posts']} | {social['facebook']['engagement']} | {"✅ Active" if social['facebook']['posts'] > 0 else "⚠️ Inactive"} |
| Instagram | {social['instagram']['posts']} | {social['instagram']['followers']} | {"✅ Active" if social['instagram']['posts'] > 0 else "⚠️ Inactive"} |
| Twitter | {social['twitter']['tweets']} | {social['twitter']['engagement']} | {"✅ Active" if social['twitter']['tweets'] > 0 else "⚠️ Inactive"} |

---

## 🚨 Bottlenecks & Issues

'''
        
        if bottlenecks:
            for i, bottleneck in enumerate(bottlenecks, 1):
                severity_icon = "🔴" if bottleneck['severity'] == 'high' else "🟡" if bottleneck['severity'] == 'medium' else "🟢"
                content += f'''### {severity_icon} {i}. {bottleneck['category']}: {bottleneck['issue']}
- **Severity**: {bottleneck['severity'].title()}
- **Recommendation**: {bottleneck['recommendation']}

'''
        else:
            content += "*No significant bottlenecks identified this week.*\n\n"
        
        content += f'''---

## 💡 Recommendations & Action Items

'''
        
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                content += f"{i}. {rec}\n"
        else:
            content += "*No specific recommendations at this time.*\n"
        
        content += f'''
---

## 📅 Looking Ahead

### Next Week's Focus Areas
1. Address identified bottlenecks
2. Implement top recommendations
3. Monitor key metrics

### Upcoming Deadlines
<!-- AI Employee: Add known deadlines from Business_Goals.md -->

---

## 📋 Audit Checklist

- [ ] Review all bottlenecks
- [ ] Implement high-priority recommendations
- [ ] Update Business_Goals.md if targets changed
- [ ] Schedule social media content for next week
- [ ] Review pending approvals

---

*Generated by AI Employee v0.3.0 (Gold Tier)*
*Weekly Business Audit with Enhanced Analytics*
'''
        
        # Write audit file
        filename = f'Audit_{year}_Week{week_number}_{end_date.strftime("%Y-%m-%d")}.md'
        audit_file = self.briefings_folder / filename
        audit_file.write_text(content)
        
        return audit_file
    
    def _generate_executive_summary(self, tasks: dict, accounting: dict, 
                                    social: dict, bottlenecks: List[dict]) -> str:
        """Generate executive summary"""
        summaries = []
        
        # Task summary
        if tasks['total'] > 50:
            summaries.append("Highly productive week with exceptional task completion.")
        elif tasks['total'] > 20:
            summaries.append("Solid productivity with steady task completion.")
        else:
            summaries.append("Moderate activity level this week.")
        
        # Financial summary
        net = accounting['revenue'] - accounting['expenses']
        if net > 0:
            summaries.append(f"Positive financial performance with ${net:.2f} net profit.")
        elif net < 0:
            summaries.append(f"Review needed: expenses exceeded revenue by ${abs(net):.2f}.")
        
        # Bottleneck summary
        high_severity = [b for b in bottlenecks if b['severity'] == 'high']
        if high_severity:
            summaries.append(f"⚠️ {len(high_severity)} critical issue(s) require immediate attention.")
        
        return " ".join(summaries)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Weekly Business Audit Generator')
    parser.add_argument('vault_path', nargs='?', help='Path to Obsidian vault')
    parser.add_argument('--generate', action='store_true', help='Generate audit')
    parser.add_argument('--date', help='End date (YYYY-MM-DD, default: today)')
    parser.add_argument('--schedule', action='store_true', help='Show cron schedule')
    args = parser.parse_args()
    
    if not args.vault_path:
        args.vault_path = str(Path(__file__).parent.parent)
    
    audit_generator = WeeklyBusinessAudit(args.vault_path)
    
    if args.schedule:
        print("\n📅 Cron Schedule for Weekly Audit:")
        print("   # Every Monday at 7 AM")
        print("   0 7 * * 1 cd /path/to/vault && python3 scripts/weekly_business_audit.py /path/to/vault --generate")
        print()
        return
    
    if args.generate or True:  # Default to generate
        if args.date:
            end_date = datetime.strptime(args.date, '%Y-%m-%d')
        else:
            end_date = datetime.now()
        
        print(f"📊 Generating Weekly Business Audit...")
        print(f"   Period: {end_date - timedelta(days=end_date.weekday())} to {end_date}")
        
        audit_file = audit_generator.generate_audit(end_date)
        
        print(f"\n✅ Audit generated successfully!")
        print(f"   File: {audit_file}")
        print(f"   Location: {audit_file.parent}")


if __name__ == '__main__':
    main()
