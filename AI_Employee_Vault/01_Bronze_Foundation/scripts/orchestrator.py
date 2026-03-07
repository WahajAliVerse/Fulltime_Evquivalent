"""
orchestrator.py - Master process for AI Employee

This is the central orchestrator that:
1. Monitors the Needs_Action folder for new items
2. Triggers Claude Code to process pending tasks
3. Manages the approval workflow
4. Updates the Dashboard.md with current status
5. Handles scheduled tasks (daily briefings, weekly audits)

Usage:
    python orchestrator.py /path/to/vault

Or with defaults:
    python orchestrator.py
"""

import sys
import os
import subprocess
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import json
import re


class Orchestrator:
    """Main orchestrator for the AI Employee system"""
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between orchestration checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Setup directories
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.logs_dir = self.vault_path / 'Logs'
        self.in_progress = self.vault_path / 'In_Progress'
        
        # Ensure all directories exist
        for directory in [self.needs_action, self.pending_approval, self.approved,
                         self.rejected, self.done, self.plans, self.logs_dir, self.in_progress]:
            directory.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = self._setup_logging()
        
        # Dashboard file
        self.dashboard_file = self.vault_path / 'Dashboard.md'
        
        # Track processed files
        self.processed_files = set()
        
        # Claude Code configuration
        self.claude_model = os.getenv('CLAUDE_MODEL', 'claude-3-5-sonnet-20241022')
        self.max_iterations = int(os.getenv('MAX_CLAUDE_ITERATIONS', '10'))
        
        # Load state
        self._load_state()
        
        self.logger.info(f'Orchestrator initialized for vault: {self.vault_path}')
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging to file and console"""
        logger = logging.getLogger('Orchestrator')
        logger.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler
        log_file = self.logs_dir / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Add handlers
        if not logger.handlers:
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
        
        return logger
    
    def _load_state(self):
        """Load orchestrator state from disk"""
        state_file = self.vault_path / '.orchestrator_state.json'
        if state_file.exists():
            try:
                with open(state_file, 'r') as f:
                    state = json.load(f)
                    self.processed_files = set(state.get('processed_files', []))
                    self.logger.info(f'Loaded state with {len(self.processed_files)} processed files')
            except Exception as e:
                self.logger.warning(f'Could not load state: {e}')
                self.processed_files = set()
        else:
            self.processed_files = set()
    
    def _save_state(self):
        """Save orchestrator state to disk"""
        state_file = self.vault_path / '.orchestrator_state.json'
        try:
            with open(state_file, 'w') as f:
                json.dump({
                    'processed_files': list(self.processed_files),
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
        except Exception as e:
            self.logger.warning(f'Could not save state: {e}')
    
    def _log_action(self, action_type: str, details: dict, status: str = 'success'):
        """
        Log an action to the audit log.
        
        Args:
            action_type: Type of action (e.g., 'file_processed', 'claude_triggered')
            details: Dict with action details
            status: success, failure, pending
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': 'orchestrator',
            'status': status,
            **details
        }
        
        # Append to daily log
        log_file = self.logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}.json'
        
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
    
    def get_pending_items(self) -> List[Path]:
        """
        Get list of pending items in Needs_Action folder.
        
        Returns:
            List of Path objects for pending .md files
        """
        pending = []
        
        try:
            for file_path in self.needs_action.iterdir():
                if file_path.suffix == '.md' and file_path.name not in self.processed_files:
                    # Check if file is being written to (skip if modified in last 2 seconds)
                    try:
                        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if datetime.now() - mtime < timedelta(seconds=2):
                            continue
                    except:
                        pass
                    
                    pending.append(file_path)
        except Exception as e:
            self.logger.error(f'Error scanning Needs_Action: {e}')
        
        return sorted(pending, key=lambda p: p.stat().st_mtime)
    
    def get_approval_items(self) -> List[Path]:
        """
        Get list of items pending approval.
        
        Returns:
            List of Path objects for pending approval files
        """
        pending = []
        
        try:
            for file_path in self.pending_approval.iterdir():
                if file_path.suffix == '.md':
                    pending.append(file_path)
        except Exception as e:
            self.logger.error(f'Error scanning Pending_Approval: {e}')
        
        return pending
    
    def get_approved_items(self) -> List[Path]:
        """
        Get list of approved items ready for execution.
        
        Returns:
            List of Path objects for approved files
        """
        approved = []
        
        try:
            for file_path in self.approved.iterdir():
                if file_path.suffix == '.md':
                    approved.append(file_path)
        except Exception as e:
            self.logger.error(f'Error scanning Approved: {e}')
        
        return approved
    
    def trigger_claude(self, prompt: str, state_file: Optional[Path] = None) -> bool:
        """
        Trigger Claude Code to process a task.
        
        Args:
            prompt: The prompt to give Claude
            state_file: Optional state file for tracking progress
            
        Returns:
            True if Claude completed successfully, False otherwise
        """
        try:
            self.logger.info(f'Triggering Claude Code with prompt: {prompt[:100]}...')
            
            # Build the claude command
            cmd = [
                'claude',
                '--model', self.claude_model,
                '--prompt', prompt
            ]
            
            # Add working directory
            result = subprocess.run(
                cmd,
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            # Log the result
            if result.returncode == 0:
                self.logger.info('Claude Code completed successfully')
                self._log_action('claude_execution', {
                    'prompt': prompt[:200],
                    'stdout_length': len(result.stdout),
                    'stderr_length': len(result.stderr) if result.stderr else 0
                }, 'success')
                return True
            else:
                self.logger.error(f'Claude Code failed with code {result.returncode}')
                self.logger.error(f'Stderr: {result.stderr}')
                self._log_action('claude_execution', {
                    'prompt': prompt[:200],
                    'error': result.stderr
                }, 'failure')
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error('Claude Code timed out after 5 minutes')
            self._log_action('claude_execution', {
                'prompt': prompt[:200],
                'error': 'timeout'
            }, 'failure')
            return False
        except Exception as e:
            self.logger.error(f'Error triggering Claude Code: {e}')
            self._log_action('claude_execution', {
                'prompt': prompt[:200],
                'error': str(e)
            }, 'failure')
            return False
    
    def process_needs_action(self):
        """Process all items in the Needs_Action folder"""
        pending_items = self.get_pending_items()
        
        if not pending_items:
            return
        
        self.logger.info(f'Found {len(pending_items)} pending item(s) in Needs_Action')
        
        # Build a comprehensive prompt for Claude
        files_to_process = [item.name for item in pending_items]
        
        prompt = f'''You are the AI Employee assistant. Process the following files in the Needs_Action folder:

{', '.join(files_to_process)}

For each file:
1. Read and understand the content
2. Determine what action is needed
3. If the action requires human approval, create a file in /Pending_Approval with clear details
4. If the action can be auto-approved per Company_Handbook.md rules, proceed with the action
5. Create a plan file in /Plans/ for complex multi-step tasks
6. Move processed files to /Done/ when complete

Refer to Company_Handbook.md for decision-making rules and Business_Goals.md for priorities.

After processing all files, update Dashboard.md with:
- Count of items processed
- Any new items in Pending_Approval
- Summary of actions taken

Remember: When in doubt, request human approval rather than acting autonomously.'''
        
        # Trigger Claude
        success = self.trigger_claude(prompt)
        
        if success:
            # Mark files as processed
            for item in pending_items:
                self.processed_files.add(item.name)
            
            self._save_state()
            self._log_action('batch_process', {
                'files_processed': len(pending_items),
                'files': files_to_process
            }, 'success')
    
    def process_approved_items(self):
        """Process approved items that are ready for execution"""
        approved_items = self.get_approved_items()
        
        if not approved_items:
            return
        
        self.logger.info(f'Found {len(approved_items)} approved item(s) ready for execution')
        
        for item in approved_items:
            try:
                # Read the approval file to understand what action to take
                content = item.read_text()
                
                # Extract action type from frontmatter
                action_type = 'unknown'
                for line in content.split('\n'):
                    if line.startswith('action:'):
                        action_type = line.split(':')[1].strip()
                        break
                
                self.logger.info(f'Executing approved action: {action_type} from {item.name}')
                
                # For Bronze tier, we log the action and move to Done
                # In higher tiers, this is where MCP servers would be invoked
                
                self._log_action('approved_execution', {
                    'file': item.name,
                    'action_type': action_type
                }, 'success')
                
                # Move to Done
                dest = self.done / item.name
                item.rename(dest)
                
                # Also move metadata file if exists
                meta_file = item.with_suffix('.meta.json')
                if meta_file.exists():
                    meta_file.rename(self.done / meta_file.name)
                
                self.logger.info(f'Moved {item.name} to Done')
                
            except Exception as e:
                self.logger.error(f'Error processing approved item {item.name}: {e}')
                self._log_action('approved_execution', {
                    'file': item.name,
                    'error': str(e)
                }, 'failure')
    
    def update_dashboard(self):
        """Update the Dashboard.md with current status"""
        try:
            if not self.dashboard_file.exists():
                self.logger.warning('Dashboard.md not found, skipping update')
                return
            
            # Count items in each folder
            needs_action_count = len(list(self.needs_action.glob('*.md')))
            pending_approval_count = len(list(self.pending_approval.glob('*.md')))
            approved_count = len(list(self.approved.glob('*.md')))
            
            # Count today's completed items
            today = datetime.now().strftime('%Y-%m-%d')
            done_today = 0
            for f in self.done.iterdir():
                if f.is_file():
                    try:
                        mtime = datetime.fromtimestamp(f.stat().st_mtime)
                        if mtime.strftime('%Y-%m-%d') == today:
                            done_today += 1
                    except:
                        pass
            
            # Read current dashboard
            content = self.dashboard_file.read_text()
            
            # Update timestamp
            content = re.sub(
                r'last_updated:.*',
                f'last_updated: {datetime.now().isoformat()}',
                content
            )
            
            # Update metrics table
            content = re.sub(
                r'\|\s*\*\*Pending Actions\*\*\s*\|.*\|',
                f'| **Pending Actions** | {needs_action_count} | {"✅ Clear" if needs_action_count == 0 else "⚠️ Action needed"} |',
                content
            )
            
            content = re.sub(
                r'\|\s*\*\*Pending Approvals\*\*\s*\|.*\|',
                f'| **Pending Approvals** | {pending_approval_count} | {"✅ Clear" if pending_approval_count == 0 else "⚠️ Review needed"} |',
                content
            )
            
            content = re.sub(
                r'\|\s*\*\*Tasks Completed Today\*\*\s*\|.*\|',
                f'| **Tasks Completed Today** | {done_today} | - |',
                content
            )
            
            # Write updated dashboard
            self.dashboard_file.write_text(content)
            
            self.logger.info(f'Dashboard updated: {needs_action_count} pending, {pending_approval_count} approvals, {done_today} done today')
            
        except Exception as e:
            self.logger.error(f'Error updating dashboard: {e}')
    
    def check_processed_files(self):
        """
        Check if files in Needs_Action have been processed and moved.
        Reset processed_files set if folder is empty.
        """
        pending_items = self.get_pending_items()
        
        if not pending_items and len(self.processed_files) > 0:
            # All files processed, reset the set
            self.processed_files.clear()
            self._save_state()
            self.logger.info('All pending files processed, reset processed_files set')
    
    def run(self):
        """Main orchestration loop"""
        self.logger.info('=' * 60)
        self.logger.info('Starting AI Employee Orchestrator')
        self.logger.info(f'Vault: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        self.logger.info('=' * 60)
        
        try:
            while True:
                try:
                    # Process pending items
                    self.process_needs_action()
                    
                    # Process approved items
                    self.process_approved_items()
                    
                    # Update dashboard
                    self.update_dashboard()
                    
                    # Check if all files processed
                    self.check_processed_files()
                    
                except Exception as e:
                    self.logger.error(f'Error in orchestration loop: {e}')
                
                # Wait before next cycle
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
            self._save_state()
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            self._save_state()
            raise


def main():
    """Main entry point"""
    # Parse arguments
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default: look for vault in same directory
        vault_path = str(Path(__file__).parent)
    
    # Check if vault exists
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    # Check if Claude Code is available
    try:
        result = subprocess.run(['claude', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print('Warning: Claude Code not found or not working. Install with: npm install -g @anthropic/claude-code')
    except FileNotFoundError:
        print('Warning: Claude Code not found. Install with: npm install -g @anthropic/claude-code')
    
    # Create and run orchestrator
    orchestrator = Orchestrator(vault_path)
    orchestrator.run()


if __name__ == '__main__':
    main()
