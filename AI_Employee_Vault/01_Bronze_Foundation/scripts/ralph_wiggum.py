#!/usr/bin/env python3
"""
ralph_wiggum.py - Stop hook for autonomous multi-step task completion

This implements the "Ralph Wiggum" pattern: a Stop hook that intercepts 
Claude's exit and feeds the prompt back until the task is complete.

Usage:
    python ralph_wiggum.py "Your task description" --vault /path/to/vault --max-iterations 10
"""

import argparse
import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime


def check_task_complete(vault_path: Path, task_file: str = None) -> bool:
    """
    Check if the task has been marked as complete.
    
    Strategies:
    1. Check if task file was moved to /Done
    2. Check for completion marker file
    3. Check for completion promise in output
    """
    done_folder = vault_path / 'Done'
    
    if task_file:
        # Check if original file was moved to Done
        if (done_folder / task_file).exists():
            return True
    
    # Check for any new files in Done (last 5 minutes)
    now = datetime.now()
    try:
        for f in done_folder.iterdir():
            if f.is_file():
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                if (now - mtime).total_seconds() < 300:  # 5 minutes
                    return True
    except:
        pass
    
    return False


def run_claude(prompt: str, vault_path: Path, model: str = None) -> tuple:
    """
    Run Claude Code with the given prompt.
    
    Returns:
        Tuple of (success: bool, output: str, completed: bool)
    """
    cmd = ['claude']
    
    if model:
        cmd.extend(['--model', model])
    
    cmd.extend(['--prompt', prompt])
    
    try:
        result = subprocess.run(
            cmd,
            cwd=str(vault_path),
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        output = result.stdout
        if result.stderr:
            output += f"\n\nStderr:\n{result.stderr}"
        
        success = result.returncode == 0
        
        # Check for completion promise in output
        completed = '<promise>TASK_COMPLETE</promise>' in output or \
                   'TASK_COMPLETE' in output or \
                   check_task_complete(vault_path)
        
        return success, output, completed
        
    except subprocess.TimeoutExpired:
        return False, "Claude Code timed out after 10 minutes", False
    except FileNotFoundError:
        return False, "Claude Code not found. Install with: npm install -g @anthropic/claude-code", False
    except Exception as e:
        return False, f"Error running Claude Code: {e}", False


def ralph_loop(prompt: str, vault_path: Path, max_iterations: int = 10, model: str = None) -> bool:
    """
    Run the Ralph Wiggum loop until task is complete or max iterations reached.
    
    Args:
        prompt: The task description
        vault_path: Path to the Obsidian vault
        max_iterations: Maximum number of iterations
        model: Claude model to use
        
    Returns:
        True if task completed, False otherwise
    """
    print(f"🚀 Starting Ralph Wiggum Loop")
    print(f"   Task: {prompt[:100]}{'...' if len(prompt) > 100 else ''}")
    print(f"   Vault: {vault_path}")
    print(f"   Max iterations: {max_iterations}")
    print()
    
    iteration = 0
    full_context = prompt
    
    while iteration < max_iterations:
        iteration += 1
        print(f"📍 Iteration {iteration}/{max_iterations}")
        print(f"   Running Claude Code...")
        
        success, output, completed = run_claude(full_context, vault_path, model)
        
        if not success:
            print(f"   ❌ Claude Code failed:")
            print(f"   {output[:500]}")
            return False
        
        print(f"   ✅ Claude Code completed")
        
        if completed:
            print(f"   🎉 Task marked as complete!")
            return True
        
        # Add output to context for next iteration
        full_context = f"""{prompt}

---
PREVIOUS ATTEMPT OUTPUT (Iteration {iteration}):
{output}
---

Continue working on this task. If you believe the task is complete, 
output <promise>TASK_COMPLETE</promise> or move the relevant files to the /Done folder.

If you encountered an error or obstacle, try a different approach."""
        
        print(f"   🔄 Continuing to next iteration...")
        print()
    
    print(f"⚠️  Max iterations ({max_iterations}) reached without completion")
    return False


def main():
    parser = argparse.ArgumentParser(
        description='Ralph Wiggum Stop Hook for autonomous task completion'
    )
    parser.add_argument(
        'prompt',
        help='The task description/prompt'
    )
    parser.add_argument(
        '--vault', '-v',
        default='.',
        help='Path to the Obsidian vault (default: current directory)'
    )
    parser.add_argument(
        '--max-iterations', '-m',
        type=int,
        default=10,
        help='Maximum number of iterations (default: 10)'
    )
    parser.add_argument(
        '--model',
        default=None,
        help='Claude model to use (default: from config)'
    )
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault).resolve()
    
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    success = ralph_loop(
        prompt=args.prompt,
        vault_path=vault_path,
        max_iterations=args.max_iterations,
        model=args.model
    )
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
