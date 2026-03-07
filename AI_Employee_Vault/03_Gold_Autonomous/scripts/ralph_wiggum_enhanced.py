#!/usr/bin/env python3
"""
ralph_wiggum_enhanced.py - Enhanced Ralph Wiggum Loop for Autonomous Multi-Step Completion

This is the enhanced version of the Ralph Wiggum pattern that enables
truly autonomous multi-step task completion for the AI Employee.

The Ralph Wiggum pattern works by:
1. Intercepting Claude's exit attempt
2. Checking if the task is truly complete
3. If not complete, feeding the output back as context
4. Continuing until task completion or max iterations

Gold Tier Enhancements:
- State persistence across sessions
- Task decomposition for complex tasks
- Progress tracking and reporting
- Error recovery within the loop
- Integration with audit logging

Usage:
    python3 ralph_wiggum_enhanced.py "Process all pending invoices" --vault /path/to/vault
"""

import sys
import os
import json
import subprocess
import argparse
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable

# Add scripts to path
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))


class TaskState:
    """Represents the state of a task being processed"""
    
    def __init__(self, task_id: str, task_description: str, vault_path: Path):
        self.task_id = task_id
        self.task_description = task_description
        self.vault_path = vault_path
        
        self.status = 'pending'  # pending, in_progress, completed, failed
        self.iteration = 0
        self.max_iterations = 10
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.completed_at = None
        
        self.context = []  # Conversation history
        self.outputs = []  # Claude outputs
        self.errors = []   # Errors encountered
        
        self.subtasks = []  # Decomposed subtasks
        self.completed_subtasks = []
        
        self.state_file = vault_path / '.tasks' / f'{task_id}.json'
    
    def save(self):
        """Save state to file"""
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'task_id': self.task_id,
            'task_description': self.task_description,
            'status': self.status,
            'iteration': self.iteration,
            'max_iterations': self.max_iterations,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'context': self.context[-10:],  # Last 10 entries
            'outputs': self.outputs[-5:],   # Last 5 outputs
            'errors': self.errors[-5:],     # Last 5 errors
            'subtasks': self.subtasks,
            'completed_subtasks': self.completed_subtasks
        }
        
        with open(self.state_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load(self) -> bool:
        """Load state from file"""
        if not self.state_file.exists():
            return False
        
        try:
            with open(self.state_file, 'r') as f:
                data = json.load(f)
            
            self.status = data.get('status', 'pending')
            self.iteration = data.get('iteration', 0)
            self.context = data.get('context', [])
            self.outputs = data.get('outputs', [])
            self.errors = data.get('errors', [])
            self.subtasks = data.get('subtasks', [])
            self.completed_subtasks = data.get('completed_subtasks', [])
            
            return True
        except:
            return False
    
    def is_complete(self) -> bool:
        """Check if task is complete"""
        # Check status
        if self.status == 'completed':
            return True
        
        # Check if task file was moved to Done
        done_folder = self.vault_path / 'Done'
        if done_folder.exists():
            # Look for files created/modified in last 5 minutes
            now = datetime.now()
            for f in done_folder.iterdir():
                if f.is_file():
                    try:
                        mtime = datetime.fromtimestamp(f.stat().st_mtime)
                        if (now - mtime).total_seconds() < 300:
                            return True
                    except:
                        pass
        
        # Check for completion promise in last output
        if self.outputs:
            last_output = self.outputs[-1]
            if '<promise>TASK_COMPLETE</promise>' in last_output:
                return True
            if 'TASK_COMPLETE' in last_output:
                return True
        
        return False
    
    def add_context(self, message: str):
        """Add message to context"""
        self.context.append({
            'role': 'user',
            'content': message,
            'timestamp': datetime.now().isoformat()
        })
        self.updated_at = datetime.now()
    
    def add_output(self, output: str):
        """Add Claude output"""
        self.outputs.append({
            'content': output,
            'timestamp': datetime.now().isoformat()
        })
        self.updated_at = datetime.now()
    
    def add_error(self, error: str):
        """Add error to state"""
        self.errors.append({
            'error': error,
            'timestamp': datetime.now().isoformat()
        })
        self.updated_at = datetime.now()


class RalphWiggumLoop:
    """
    Enhanced Ralph Wiggum Loop for autonomous task completion.
    """
    
    def __init__(self, vault_path: str, max_iterations: int = 10,
                 persistence: bool = True, audit_logging: bool = True):
        self.vault_path = Path(vault_path)
        self.max_iterations = max_iterations
        self.persistence = persistence
        self.audit_logging = audit_logging
        
        # Tasks folder for persistence
        self.tasks_folder = self.vault_path / '.tasks'
        self.tasks_folder.mkdir(parents=True, exist_ok=True)
        
        # Import audit logger if enabled
        if self.audit_logging:
            try:
                from audit_logger import AuditLogger
                self.audit_logger = AuditLogger(vault_path)
            except:
                self.audit_logger = None
        else:
            self.audit_logger = None
        
        # Error recovery
        if self.audit_logging:
            try:
                from error_recovery import ErrorHandler
                self.error_handler = ErrorHandler(vault_path)
            except:
                self.error_handler = None
        else:
            self.error_handler = None
    
    def create_task(self, task_description: str) -> TaskState:
        """Create a new task"""
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        task = TaskState(task_id, task_description, self.vault_path)
        task.max_iterations = self.max_iterations
        
        if self.persistence:
            task.save()
        
        return task
    
    def decompose_task(self, task: TaskState) -> List[str]:
        """
        Decompose complex task into subtasks using Claude.
        
        Returns:
            List of subtask descriptions
        """
        prompt = f"""Break down this task into specific, actionable subtasks (3-7 items):

Task: {task.task_description}

For each subtask:
1. Make it specific and actionable
2. Order them logically
3. Identify dependencies

Return ONLY a JSON array of subtask strings, no other text.

Example format:
["Subtask 1 description", "Subtask 2 description", ...]
"""
        
        try:
            result = subprocess.run(
                ['claude', '--prompt', prompt],
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                # Try to parse JSON from output
                output = result.stdout.strip()
                
                # Extract JSON array
                import re
                json_match = re.search(r'\[.*\]', output, re.DOTALL)
                if json_match:
                    subtasks = json.loads(json_match.group())
                    task.subtasks = subtasks
                    task.save()
                    return subtasks
        except Exception as e:
            task.add_error(str(e))
        
        # Fallback: no decomposition
        return [task.task_description]
    
    def run_iteration(self, task: TaskState) -> str:
        """
        Run one iteration of Claude on the task.
        
        Returns:
            Claude's output
        """
        # Build prompt
        prompt = self._build_prompt(task)
        
        try:
            # Run Claude
            result = subprocess.run(
                ['claude', '--prompt', prompt],
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            output = result.stdout
            
            if result.returncode != 0:
                error_msg = result.stderr or f"Claude exited with code {result.returncode}"
                task.add_error(error_msg)
                
                # Try error recovery
                if self.error_handler:
                    self.error_handler.handle_error(
                        Exception(error_msg),
                        context=f"Ralph Wiggum iteration {task.iteration}",
                        service='claude'
                    )
            
            task.add_output(output)
            
            # Log action
            if self.audit_logger:
                self.audit_logger.log_action(
                    'ralph_wiggum_iteration',
                    {
                        'task_id': task.task_id,
                        'iteration': task.iteration,
                        'output_length': len(output)
                    },
                    actor='ai'
                )
            
            return output
            
        except subprocess.TimeoutExpired:
            error_msg = "Claude timed out after 5 minutes"
            task.add_error(error_msg)
            return f"Error: {error_msg}"
        
        except Exception as e:
            error_msg = str(e)
            task.add_error(error_msg)
            return f"Error: {error_msg}"
    
    def _build_prompt(self, task: TaskState) -> str:
        """Build prompt for Claude"""
        # Base prompt
        prompt = f"""You are the AI Employee assistant. Work on this task until completion:

**Task**: {task.task_description}
"""
        
        # Add subtasks if decomposed
        if task.subtasks:
            prompt += "\n**Subtasks**:\n"
            for i, subtask in enumerate(task.subtasks, 1):
                status = "✅" if subtask in task.completed_subtasks else "⏳"
                prompt += f"{i}. {status} {subtask}\n"
        
        # Add previous context (last 3 iterations)
        if task.outputs:
            prompt += "\n**Previous Iterations**:\n"
            for i, output in enumerate(task.outputs[-3:], 1):
                iteration_num = task.iteration - len(task.outputs) + i
                prompt += f"\n--- Iteration {iteration_num} Output ---\n"
                prompt += output[:2000]  # Limit context
                prompt += "\n"
        
        # Add error context if any
        if task.errors:
            prompt += "\n**Errors to Address**:\n"
            for error in task.errors[-2:]:
                prompt += f"- {error['error']}\n"
        
        # Add completion instructions
        prompt += """
**Instructions**:
1. Continue working on the task from where it left off
2. If you encounter an error, try a different approach
3. When the task is complete, output: <promise>TASK_COMPLETE</promise>
4. If the task requires human approval, create a file in /Pending_Approval/

**Current Iteration**: {iteration}/{max_iterations}
""".format(iteration=task.iteration + 1, max_iterations=task.max_iterations)
        
        return prompt
    
    def check_completion_strategies(self, task: TaskState) -> bool:
        """Check various completion strategies"""
        # Strategy 1: Check for completion promise
        if task.outputs:
            last_output = task.outputs[-1]
            if '<promise>TASK_COMPLETE</promise>' in last_output:
                return True
            if 'TASK_COMPLETE' in last_output:
                return True
        
        # Strategy 2: Check if files moved to Done
        done_folder = self.vault_path / 'Done'
        if done_folder.exists():
            now = datetime.now()
            for f in done_folder.iterdir():
                if f.is_file():
                    try:
                        mtime = datetime.fromtimestamp(f.stat().st_mtime)
                        if (now - mtime).total_seconds() < 60:
                            return True
                    except:
                        pass
        
        # Strategy 3: Check if all subtasks completed
        if task.subtasks and task.completed_subtasks:
            if len(task.completed_subtasks) >= len(task.subtasks):
                return True
        
        return False
    
    def run(self, task_description: str, resume_task_id: str = None) -> bool:
        """
        Run the Ralph Wiggum loop until task completion.
        
        Args:
            task_description: The task to complete
            resume_task_id: Optional task ID to resume
            
        Returns:
            True if task completed successfully
        """
        print(f"\n🚀 Starting Ralph Wiggum Loop")
        print(f"   Task: {task_description[:100]}...")
        print(f"   Max iterations: {self.max_iterations}")
        print(f"   Persistence: {'enabled' if self.persistence else 'disabled'}")
        print()
        
        # Create or resume task
        if resume_task_id:
            task = TaskState(resume_task_id, task_description, self.vault_path)
            if not task.load():
                print(f"❌ Could not resume task {resume_task_id}")
                return False
            print(f"📋 Resumed task: {resume_task_id}")
        else:
            task = self.create_task(task_description)
            
            # Decompose complex tasks
            if len(task_description) > 100:
                print("📋 Decomposing complex task...")
                subtasks = self.decompose_task(task)
                if subtasks:
                    print(f"   Created {len(subtasks)} subtasks")
        
        # Main loop
        while task.iteration < task.max_iterations:
            task.iteration += 1
            
            print(f"📍 Iteration {task.iteration}/{task.max_iterations}")
            
            # Check completion before starting
            if task.is_complete():
                print(f"   ✅ Task already complete!")
                task.status = 'completed'
                task.completed_at = datetime.now()
                task.save()
                return True
            
            # Run iteration
            output = self.run_iteration(task)
            
            # Check completion after iteration
            if self.check_completion_strategies(task):
                print(f"   ✅ Task completed!")
                task.status = 'completed'
                task.completed_at = datetime.now()
                task.save()
                
                if self.audit_logger:
                    self.audit_logger.log_action(
                        'ralph_wiggum_complete',
                        {
                            'task_id': task.task_id,
                            'iterations': task.iteration,
                            'duration_seconds': (task.completed_at - task.created_at).total_seconds()
                        },
                        actor='ai',
                        result='success'
                    )
                
                return True
            
            # Save state for persistence
            if self.persistence:
                task.save()
            
            print(f"   🔄 Continuing to next iteration...")
            print()
        
        # Max iterations reached
        print(f"⚠️  Max iterations ({task.max_iterations}) reached without completion")
        task.status = 'failed'
        task.save()
        
        if self.audit_logger:
            self.audit_logger.log_action(
                'ralph_wiggum_failed',
                {
                    'task_id': task.task_id,
                    'iterations': task.iteration,
                    'errors': task.errors[-5:]
                },
                actor='ai',
                result='failure'
            )
        
        return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Ralph Wiggum Loop - Autonomous Task Completion'
    )
    parser.add_argument(
        'task',
        help='Task description'
    )
    parser.add_argument(
        '--vault', '-v',
        default='.',
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--max-iterations', '-m',
        type=int,
        default=10,
        help='Maximum iterations'
    )
    parser.add_argument(
        '--resume', '-r',
        help='Resume task by ID'
    )
    parser.add_argument(
        '--no-persistence',
        action='store_true',
        help='Disable state persistence'
    )
    parser.add_argument(
        '--no-audit',
        action='store_true',
        help='Disable audit logging'
    )
    args = parser.parse_args()
    
    # Create and run loop
    loop = RalphWiggumLoop(
        vault_path=args.vault,
        max_iterations=args.max_iterations,
        persistence=not args.no_persistence,
        audit_logging=not args.no_audit
    )
    
    success = loop.run(
        task_description=args.task,
        resume_task_id=args.resume
    )
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
