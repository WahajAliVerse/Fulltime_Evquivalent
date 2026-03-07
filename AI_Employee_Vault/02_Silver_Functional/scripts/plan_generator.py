#!/usr/bin/env python3
"""
plan_generator.py - Create structured plans using Claude reasoning

This script generates detailed Plan.md files for complex tasks using Claude Code.
It analyzes the task, breaks it down into steps, identifies dependencies, and
creates a structured plan with checkboxes for tracking progress.

Usage:
    python plan_generator.py /path/to/vault --task "Process all pending emails"
    python plan_generator.py /path/to/vault --auto  # Generate plans for all Needs_Action items
"""

import sys
import os
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional


class PlanGenerator:
    """Generate structured plans using Claude reasoning"""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans_folder = self.vault_path / 'Plans'
        self.done = self.vault_path / 'Done'
        
        # Ensure plans folder exists
        self.plans_folder.mkdir(parents=True, exist_ok=True)
        
        # Load context files
        self.handbook = self._load_file('Company_Handbook.md')
        self.business_goals = self._load_file('Business_Goals.md')
        self.dashboard = self._load_file('Dashboard.md')
    
    def _load_file(self, filename: str) -> str:
        """Load a file from the vault"""
        file_path = self.vault_path / filename
        if file_path.exists():
            return file_path.read_text()
        return ""
    
    def _load_action_file(self, file_path: Path) -> dict:
        """Load an action file and parse frontmatter"""
        if not file_path.exists():
            return {}
        
        try:
            content = file_path.read_text()
            
            # Extract frontmatter
            frontmatter = {}
            body_start = 0
            
            if content.startswith('---'):
                end = content.find('---', 3)
                if end > 0:
                    frontmatter_text = content[4:end].strip()
                    body_start = end + 3
                    
                    for line in frontmatter_text.split('\n'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            frontmatter[key.strip()] = value.strip()
            
            return {
                'frontmatter': frontmatter,
                'body': content[body_start:].strip() if body_start else content,
                'full_content': content
            }
        except:
            return {}
    
    def generate_plan(self, task_description: str, context: dict = None) -> str:
        """
        Generate a plan using Claude.
        
        Args:
            task_description: Description of the task
            context: Additional context (files, goals, etc.)
            
        Returns:
            Generated plan markdown
        """
        # Build the prompt
        prompt = f'''You are an expert project planner and task coordinator. Create a detailed, actionable plan for the following task:

**Task**: {task_description}

**Context**:
- Business Goals: {self.business_goals[:500] if self.business_goals else 'Not available'}
- Company Handbook Rules: {self.handbook[:500] if self.handbook else 'Not available'}

Create a structured Plan.md file with the following sections:

1. **Objective**: Clear statement of what needs to be accomplished
2. **Priority**: High/Medium/Low with justification
3. **Steps**: Numbered checklist of specific actions
4. **Dependencies**: What needs to happen first
5. **Approval Required**: List any steps needing human approval
6. **Success Criteria**: How to know the task is complete
7. **Estimated Time**: Rough time estimate
8. **Notes**: Any additional context or considerations

Format as Markdown with proper frontmatter including:
- type: plan
- status: pending
- created: current ISO timestamp
- estimated_completion: estimated time

Be specific, actionable, and follow the Company Handbook rules for approval requirements.'''
        
        try:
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
        
        # Fallback: Create a basic plan template
        return self._create_basic_plan(task_description)
    
    def _create_basic_plan(self, task_description: str) -> str:
        """Create a basic plan without Claude"""
        timestamp = datetime.now().isoformat()
        
        return f'''---
type: plan
status: pending
created: {timestamp}
estimated_completion: 1 hour
---

# 📋 Plan: {task_description[:50]}

## Objective
{task_description}

## Priority
**Level**: Medium
**Justification**: Standard task priority

## Steps
- [ ] Review task requirements
- [ ] Identify required actions
- [ ] Execute actions
- [ ] Verify completion
- [ ] Document results

## Dependencies
None identified

## Approval Required
- [ ] Review before final execution

## Success Criteria
- Task completed successfully
- All steps documented
- Results verified

## Estimated Time
1 hour

## Notes
<!-- Add any additional context here -->

---
*Generated by AI Employee Plan Generator*
'''
    
    def generate_plan_for_file(self, file_path: Path) -> Optional[Path]:
        """
        Generate a plan for a specific action file.
        
        Args:
            file_path: Path to the action file
            
        Returns:
            Path to created plan file, or None
        """
        action_data = self._load_action_file(file_path)
        
        if not action_data:
            return None
        
        # Extract task description
        frontmatter = action_data.get('frontmatter', {})
        body = action_data.get('body', '')
        
        # Build task description from file
        task_type = frontmatter.get('type', 'task')
        subject = frontmatter.get('subject', frontmatter.get('original_name', file_path.name))
        priority = frontmatter.get('priority', 'normal')
        
        task_description = f"Process {task_type}: {subject}"
        
        if body:
            # Extract first meaningful paragraph
            first_para = body.strip().split('\n\n')[0]
            if first_para and not first_para.startswith('#'):
                task_description = f"Process {task_type}: {subject}\n\nDetails: {first_para[:200]}"
        
        # Generate plan
        plan_content = self.generate_plan(task_description)
        
        # Create plan file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        plan_filename = f'PLAN_{timestamp}_{file_path.stem}.md'
        plan_path = self.plans_folder / plan_filename
        
        plan_path.write_text(plan_content)
        
        return plan_path
    
    def generate_plans_for_all_pending(self) -> List[Path]:
        """
        Generate plans for all pending items in Needs_Action.
        
        Returns:
            List of created plan file paths
        """
        plans = []
        
        if not self.needs_action.exists():
            return plans
        
        for file_path in sorted(self.needs_action.iterdir()):
            if file_path.is_file() and file_path.suffix == '.md':
                # Check if plan already exists
                existing_plan = self.plans_folder / f'PLAN_*_{file_path.stem}.md'
                if any(self.plans_folder.glob(str(existing_plan))):
                    continue
                
                try:
                    plan_path = self.generate_plan_for_file(file_path)
                    if plan_path:
                        plans.append(plan_path)
                        print(f"✅ Created plan: {plan_path.name}")
                except Exception as e:
                    print(f"❌ Error creating plan for {file_path.name}: {e}")
        
        return plans
    
    def update_plan_status(self, plan_path: Path, status: str, 
                          completed_steps: List[int] = None) -> bool:
        """
        Update a plan's status and completed steps.
        
        Args:
            plan_path: Path to the plan file
            status: New status (pending, in_progress, completed, blocked)
            completed_steps: List of step numbers that are complete
            
        Returns:
            True if successful
        """
        if not plan_path.exists():
            return False
        
        try:
            content = plan_path.read_text()
            
            # Update status in frontmatter
            import re
            content = re.sub(
                r'status: \w+',
                f'status: {status}',
                content
            )
            
            # Update completed steps if provided
            if completed_steps:
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if line.strip().startswith('- [ ]') or line.strip().startswith('- [x]'):
                        # Extract step number
                        match = re.match(r'\s*- \[( |x)\] (\d+)\.', line)
                        if match:
                            step_num = int(match.group(2))
                            if step_num in completed_steps:
                                lines[i] = line.replace('[ ]', '[x]')
                            else:
                                lines[i] = line.replace('[x]', '[ ]')
                
                content = '\n'.join(lines)
            
            plan_path.write_text(content)
            return True
            
        except Exception as e:
            return False
    
    def get_plan_summary(self, plan_path: Path) -> dict:
        """
        Get a summary of a plan's status.
        
        Args:
            plan_path: Path to the plan file
            
        Returns:
            Dict with plan summary
        """
        if not plan_path.exists():
            return {}
        
        action_data = self._load_action_file(plan_path)
        frontmatter = action_data.get('frontmatter', {})
        body = action_data.get('body', '')
        
        # Count steps
        total_steps = body.count('- [ ]') + body.count('- [x]')
        completed_steps = body.count('- [x]')
        
        return {
            'file': plan_path.name,
            'status': frontmatter.get('status', 'unknown'),
            'type': frontmatter.get('type', 'plan'),
            'total_steps': total_steps,
            'completed_steps': completed_steps,
            'progress': f"{completed_steps}/{total_steps}" if total_steps > 0 else "0/0"
        }


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Plan Generator')
    parser.add_argument('vault_path', nargs='?', help='Path to Obsidian vault')
    parser.add_argument('--task', type=str, help='Task description for plan generation')
    parser.add_argument('--auto', action='store_true', help='Generate plans for all pending items')
    parser.add_argument('--file', type=str, help='Generate plan for specific file')
    parser.add_argument('--list', action='store_true', help='List existing plans')
    parser.add_argument('--status', type=str, help='Update plan status (pending/in_progress/completed)')
    parser.add_argument('--steps', type=str, help='Completed steps (comma-separated numbers)')
    args = parser.parse_args()
    
    if not args.vault_path:
        args.vault_path = str(Path(__file__).parent.parent)
    
    generator = PlanGenerator(args.vault_path)
    
    if args.task:
        print(f"📋 Generating plan for: {args.task[:50]}...\n")
        plan_content = generator.generate_plan(args.task)
        print(plan_content)
        print("\n💡 To save this plan, run:")
        print(f"   claude --prompt 'Save this plan to Plans folder'")
    
    elif args.auto:
        print("📋 Generating plans for all pending items...\n")
        plans = generator.generate_plans_for_all_pending()
        print(f"\n✅ Created {len(plans)} plan(s)")
    
    elif args.file:
        file_path = Path(args.file)
        if not file_path.is_absolute():
            file_path = Path(args.vault_path) / 'Needs_Action' / file_path
        
        print(f"📋 Generating plan for: {file_path.name}\n")
        plan_path = generator.generate_plan_for_file(file_path)
        
        if plan_path:
            print(f"✅ Plan created: {plan_path}")
            print(f"   Location: {plan_path}")
        else:
            print("❌ Failed to generate plan")
    
    elif args.list:
        plans_folder = Path(args.vault_path) / 'Plans'
        
        if not plans_folder.exists():
            print("📁 No plans folder found")
        else:
            plans = list(plans_folder.glob('*.md'))
            
            if not plans:
                print("📋 No plans found")
            else:
                print(f"📋 Existing Plans ({len(plans)}):\n")
                for plan in sorted(plans):
                    summary = generator.get_plan_summary(plan)
                    progress = summary.get('progress', '?')
                    status = summary.get('status', '?')
                    status_icon = "✅" if status == 'completed' else "🔄" if status == 'in_progress' else "⏳"
                    print(f"  {status_icon} {plan.name} ({progress}) - {status}")
    
    elif args.status:
        if not args.file:
            print("❌ --file required with --status")
            sys.exit(1)
        
        file_path = Path(args.file)
        if not file_path.is_absolute():
            file_path = Path(args.vault_path) / 'Plans' / file_path
        
        steps = None
        if args.steps:
            steps = [int(s.strip()) for s in args.steps.split(',')]
        
        success = generator.update_plan_status(file_path, args.status, steps)
        
        if success:
            print(f"✅ Updated plan status: {args.status}")
        else:
            print("❌ Failed to update plan")
    
    else:
        parser.print_help()
        print("\nExamples:")
        print("  python plan_generator.py /vault --task 'Process all pending invoices'")
        print("  python plan_generator.py /vault --auto")
        print("  python plan_generator.py /vault --file EMAIL_123.md")
        print("  python plan_generator.py /vault --list")
        print("  python plan_generator.py /vault --status completed --file PLAN_123.md")


if __name__ == '__main__':
    main()
