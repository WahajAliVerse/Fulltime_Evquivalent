#!/usr/bin/env python3
"""
setup_cron.py - Setup cron jobs for scheduled tasks

This script sets up cron jobs for:
- Daily CEO Briefing (7:00 AM)
- Weekly CEO Briefing (Monday 7:00 AM)
- Orchestrator health check

Usage:
    python setup_cron.py /path/to/vault --install
    python setup_cron.py /path/to/vault --remove
    python setup_cron.py /path/to/vault --list
"""

import sys
import os
import argparse
import subprocess
from pathlib import Path
from datetime import datetime


def get_python_path():
    """Get the full path to Python executable"""
    return sys.executable


def get_script_path(script_name):
    """Get the full path to a script in the same directory"""
    return Path(__file__).parent / script_name


def generate_cron_entries(vault_path: str) -> str:
    """Generate cron entries for the vault"""
    python_path = get_python_path()
    scripts_dir = str(Path(__file__).parent)
    
    # Normalize vault path
    vault_path = str(Path(vault_path).resolve())
    
    cron_entries = f'''# AI Employee Cron Jobs
# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
# Vault: {vault_path}

# Daily CEO Briefing at 7:00 AM
0 7 * * * cd {scripts_dir} && {python_path} briefing_generator.py {vault_path} --type daily >> {vault_path}/Logs/cron_briefing.log 2>&1

# Weekly CEO Briefing on Monday at 7:00 AM
0 7 * * 1 cd {scripts_dir} && {python_path} briefing_generator.py {vault_path} --type weekly >> {vault_path}/Logs/cron_briefing.log 2>&1

# Orchestrator health check every hour
0 * * * * cd {scripts_dir} && {python_path} -c "from orchestrator import Orchestrator; print('OK')" >> {vault_path}/Logs/cron_health.log 2>&1
'''
    
    return cron_entries


def install_cron(vault_path: str):
    """Install cron entries"""
    cron_entries = generate_cron_entries(vault_path)
    
    try:
        # Get current crontab
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        current_crontab = result.stdout if result.returncode == 0 else ''
        
        # Check if AI Employee entries already exist
        if 'AI Employee Cron Jobs' in current_crontab:
            print("⚠️  AI Employee cron jobs already installed")
            print("   Remove first with: python setup_cron.py --remove")
            return False
        
        # Add new entries
        new_crontab = current_crontab + '\n' + cron_entries
        
        # Install new crontab
        process = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE, 
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate(input=new_crontab.encode())
        
        if process.returncode == 0:
            print("✅ Cron jobs installed successfully")
            print("\n📋 Installed jobs:")
            print("   - Daily briefing: 7:00 AM every day")
            print("   - Weekly briefing: 7:00 AM every Monday")
            print("   - Health check: Every hour")
            print(f"\n📁 Logs will be written to: {vault_path}/Logs/")
            return True
        else:
            print(f"❌ Failed to install cron jobs: {stderr.decode()}")
            return False
            
    except FileNotFoundError:
        print("❌ crontab command not found")
        print("   This script only works on Unix-like systems with cron")
        print("\n   For Windows, use Task Scheduler instead:")
        print(f"   1. Open Task Scheduler")
        print(f"   2. Create Basic Task")
        print(f"   3. Set trigger (daily/weekly)")
        print(f"   4. Action: {get_python_path()} {get_script_path('briefing_generator.py')} {vault_path} --type daily")
        return False
    except Exception as e:
        print(f"❌ Error installing cron jobs: {e}")
        return False


def remove_cron():
    """Remove AI Employee cron entries"""
    try:
        # Get current crontab
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        
        if result.returncode != 0:
            print("No crontab installed")
            return False
        
        current_crontab = result.stdout
        
        # Filter out AI Employee entries
        lines = current_crontab.split('\n')
        new_lines = []
        skip_until_next_job = False
        
        for line in lines:
            if 'AI Employee Cron Jobs' in line:
                skip_until_next_job = True
                continue
            
            if skip_until_next_job:
                # Check if this is a blank line or comment (end of our block)
                if line.strip() == '' or (line.strip() and not line.startswith('#') and not line.startswith('0')):
                    skip_until_next_job = False
                continue
            
            new_lines.append(line)
        
        # Install new crontab
        new_crontab = '\n'.join(new_lines)
        
        process = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate(input=new_crontab.encode())
        
        if process.returncode == 0:
            print("✅ AI Employee cron jobs removed")
            return True
        else:
            print(f"❌ Failed to remove cron jobs: {stderr.decode()}")
            return False
            
    except Exception as e:
        print(f"❌ Error removing cron jobs: {e}")
        return False


def list_cron():
    """List current cron entries"""
    try:
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("Current crontab:")
            print(result.stdout)
            
            # Check for AI Employee jobs
            if 'AI Employee Cron Jobs' in result.stdout:
                print("\n✅ AI Employee cron jobs are installed")
            else:
                print("\n⚠️  AI Employee cron jobs are NOT installed")
                print("   Install with: python setup_cron.py --install")
        else:
            print("No crontab installed")
            
    except FileNotFoundError:
        print("crontab command not found (Unix-only)")
    except Exception as e:
        print(f"Error: {e}")


def create_windows_tasks(vault_path: str):
    """Create Windows Task Scheduler tasks (XML export)"""
    python_path = get_python_path()
    scripts_dir = str(Path(__file__).parent.resolve())
    vault_path = str(Path(vault_path).resolve())
    
    # Daily briefing task XML
    daily_task = f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>AI Employee Daily CEO Briefing</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>{datetime.now().strftime('%Y-%m-%dT07:00:00')}</StartBoundary>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Actions Context="Author">
    <Exec>
      <Command>{python_path}</Command>
      <Arguments>{scripts_dir}\\briefing_generator.py {vault_path} --type daily</Arguments>
    </Exec>
  </Actions>
</Task>
'''
    
    # Weekly briefing task XML
    weekly_task = f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>AI Employee Weekly CEO Briefing</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>{datetime.now().strftime('%Y-%m-%dT07:00:00')}</StartBoundary>
      <ByWeeks>1</ByWeeks>
      <DaysOfWeek>Monday</DaysOfWeek>
    </CalendarTrigger>
  </Triggers>
  <Actions Context="Author">
    <Exec>
      <Command>{python_path}</Command>
      <Arguments>{scripts_dir}\\briefing_generator.py {vault_path} --type weekly</Arguments>
    </Exec>
  </Actions>
</Task>
'''
    
    # Save XML files
    daily_file = Path(vault_path) / 'windows_daily_task.xml'
    weekly_file = Path(vault_path) / 'windows_weekly_task.xml'
    
    daily_file.write_text(daily_task)
    weekly_file.write_text(weekly_task)
    
    print("✅ Windows Task Scheduler XML files created")
    print(f"\n📁 Files created:")
    print(f"   - {daily_file}")
    print(f"   - {weekly_file}")
    print(f"\n📋 To import:")
    print(f"   1. Open Task Scheduler")
    print(f"   2. Right-click 'Task Scheduler Library'")
    print(f"   3. Select 'Import Task'")
    print(f"   4. Choose the XML file")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Setup AI Employee Cron Jobs')
    parser.add_argument('vault_path', nargs='?', help='Path to Obsidian vault')
    parser.add_argument('--install', action='store_true', help='Install cron jobs')
    parser.add_argument('--remove', action='store_true', help='Remove cron jobs')
    parser.add_argument('--list', action='store_true', help='List current cron jobs')
    parser.add_argument('--windows', action='store_true', help='Create Windows Task Scheduler files')
    args = parser.parse_args()
    
    if args.list:
        list_cron()
    elif args.remove:
        remove_cron()
    elif args.install:
        if not args.vault_path:
            print("❌ vault_path required for --install")
            sys.exit(1)
        install_cron(args.vault_path)
    elif args.windows:
        if not args.vault_path:
            print("❌ vault_path required for --windows")
            sys.exit(1)
        create_windows_tasks(args.vault_path)
    else:
        parser.print_help()
        print("\nExamples:")
        print("  python setup_cron.py /path/to/vault --install")
        print("  python setup_cron.py --list")
        print("  python setup_cron.py --remove")
        print("  python setup_cron.py /path/to/vault --windows")


if __name__ == '__main__':
    main()
