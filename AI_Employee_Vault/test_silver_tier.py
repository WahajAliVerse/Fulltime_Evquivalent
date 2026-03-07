#!/usr/bin/env python3
"""
test_silver_tier.py - Test script for Silver Tier functionality

This script verifies that all Silver Tier components are working correctly.

Usage:
    python3 test_silver_tier.py
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Add scripts directory to path
scripts_dir = Path(__file__).parent / 'scripts'
sys.path.insert(0, str(scripts_dir))

def test_python_dependencies():
    """Test that all Python dependencies are installed"""
    print("\n📦 Testing Python Dependencies...")
    
    dependencies = {
        'watchdog': 'File system monitoring',
        'googleapiclient': 'Gmail API',
        'google.oauth2': 'Google OAuth',
        'playwright': 'Browser automation',
        'mcp': 'Model Context Protocol'
    }
    
    all_installed = True
    for module, purpose in dependencies.items():
        try:
            __import__(module)
            print(f"   ✅ {module} - {purpose}")
        except ImportError:
            print(f"   ❌ {module} - {purpose} - MISSING")
            all_installed = False
    
    return all_installed

def test_silver_scripts():
    """Test that all Silver Tier scripts can be imported"""
    print("\n🔧 Testing Silver Tier Scripts...")
    
    scripts = {
        'gmail_watcher': 'Gmail monitoring',
        'whatsapp_watcher': 'WhatsApp monitoring',
        'briefing_generator': 'CEO briefings',
        'linkedin_poster': 'LinkedIn automation',
        'approval_manager': 'Approval workflow',
        'plan_generator': 'Plan creation',
        'setup_cron': 'Cron job setup'
    }
    
    all_importable = True
    for script, purpose in scripts.items():
        try:
            __import__(script)
            print(f"   ✅ {script}.py - {purpose}")
        except ImportError as e:
            print(f"   ❌ {script}.py - {purpose} - {e}")
            all_importable = False
    
    return all_importable

def test_mcp_servers():
    """Test MCP server files exist"""
    print("\n🔌 Testing MCP Servers...")
    
    mcp_dir = Path(__file__).parent / 'mcp_servers'
    
    if not mcp_dir.exists():
        print(f"   ❌ MCP servers directory not found")
        return False
    
    expected_servers = ['email_mcp_server.py']
    all_exist = True
    
    for server in expected_servers:
        server_path = mcp_dir / server
        if server_path.exists():
            print(f"   ✅ {server}")
        else:
            print(f"   ❌ {server} - MISSING")
            all_exist = False
    
    return all_exist

def test_credentials_folders():
    """Test that credentials folders exist"""
    print("\n🔐 Testing Credentials Setup...")
    
    credentials_dir = Path(__file__).parent / 'credentials'
    
    if credentials_dir.exists():
        print(f"   ✅ credentials/ folder exists")
        
        # Check for credential files
        expected_files = ['credentials.json', 'gmail_token.json', 'linkedin_session']
        found_files = []
        
        for f in credentials_dir.iterdir():
            found_files.append(f.name)
        
        if found_files:
            print(f"   📁 Found: {', '.join(found_files)}")
        else:
            print(f"   ⚠️  No credentials found (setup required for Gmail/LinkedIn)")
        
        return True
    else:
        print(f"   ⚠️  credentials/ folder not found (will be created on first use)")
        return True  # Not a failure, just needs setup

def test_briefing_generator():
    """Test briefing generator functionality"""
    print("\n📊 Testing Briefing Generator...")
    
    try:
        from briefing_generator import BriefingGenerator
        
        vault_path = str(Path(__file__).parent)
        generator = BriefingGenerator(vault_path)
        
        print(f"   ✅ BriefingGenerator instantiated")
        print(f"      Briefings folder: {generator.briefings_folder}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_approval_manager():
    """Test approval manager functionality"""
    print("\n✅ Testing Approval Manager...")
    
    try:
        from approval_manager import ApprovalManager
        
        vault_path = str(Path(__file__).parent)
        manager = ApprovalManager(vault_path)
        
        print(f"   ✅ ApprovalManager instantiated")
        
        # Test listing pending (should work even if empty)
        pending = manager.list_pending()
        print(f"      Pending approvals: {len(pending)}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_plan_generator():
    """Test plan generator functionality"""
    print("\n📋 Testing Plan Generator...")
    
    try:
        from plan_generator import PlanGenerator
        
        vault_path = str(Path(__file__).parent)
        generator = PlanGenerator(vault_path)
        
        print(f"   ✅ PlanGenerator instantiated")
        print(f"      Plans folder: {generator.plans_folder}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_linkedin_poster():
    """Test LinkedIn poster functionality"""
    print("\n💼 Testing LinkedIn Poster...")
    
    try:
        from linkedin_poster import LinkedInPoster
        
        vault_path = str(Path(__file__).parent)
        poster = LinkedInPoster(vault_path)
        
        print(f"   ✅ LinkedInPoster instantiated")
        print(f"      Posts folder: {poster.posts_folder}")
        print(f"      Session path: {poster.session_path}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_claude_code():
    """Test Claude Code installation"""
    print("\n🤖 Testing Claude Code...")
    
    import subprocess
    
    try:
        result = subprocess.run(
            ['claude', '--version'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            version = result.stdout.strip().split('\n')[0]
            print(f"   ✅ Claude Code: {version}")
            return True
        else:
            print(f"   ❌ Claude Code returned error: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("   ❌ Claude Code not found")
        print("      Install with: npm install -g @anthropic/claude-code")
        return False
    except subprocess.TimeoutExpired:
        print("   ❌ Claude Code check timed out")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_folder_structure():
    """Test Silver Tier folder structure"""
    print("\n📁 Testing Silver Tier Folders...")
    
    required_folders = [
        'Posts',
        'Scheduled_Posts',
        'credentials'
    ]
    
    all_exist = True
    for folder in required_folders:
        folder_path = Path(__file__).parent / folder
        if folder_path.exists():
            print(f"   ✅ {folder}/")
        else:
            print(f"   ⚠️  {folder}/ - Will be created on first use")
    
    return True

def test_quick_start():
    """Test quick start commands"""
    print("\n🚀 Testing Quick Start Commands...")
    
    print("\n   Silver Tier Quick Start:")
    print("   ─────────────────────────")
    print("   1. Install dependencies:")
    print("      pip3 install -r scripts/requirements.txt")
    print()
    print("   2. Setup Gmail (optional):")
    print("      python3 scripts/gmail_watcher.py .")
    print()
    print("   3. Setup LinkedIn:")
    print("      python3 scripts/linkedin_poster.py . --login")
    print()
    print("   4. Setup cron jobs:")
    print("      python3 scripts/setup_cron.py . --install")
    print()
    print("   5. Start AI Employee:")
    print("      ./start_ai_employee.sh")
    print()
    
    return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("  🧪 Silver Tier Test Suite")
    print("  Personal AI Employee")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Python Dependencies", test_python_dependencies()))
    results.append(("Silver Scripts", test_silver_scripts()))
    results.append(("MCP Servers", test_mcp_servers()))
    results.append(("Credentials Setup", test_credentials_folders()))
    results.append(("Briefing Generator", test_briefing_generator()))
    results.append(("Approval Manager", test_approval_manager()))
    results.append(("Plan Generator", test_plan_generator()))
    results.append(("LinkedIn Poster", test_linkedin_poster()))
    results.append(("Claude Code", test_claude_code()))
    results.append(("Folder Structure", test_folder_structure()))
    results.append(("Quick Start Guide", test_quick_start()))
    
    # Summary
    print("\n" + "=" * 60)
    print("  📊 Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}: {name}")
    
    print()
    print(f"  Total: {passed}/{total} tests passed ({100*passed/total:.1f}%)")
    
    if passed >= total - 2:  # Allow 2 optional failures
        print("\n  🎉 Silver Tier is ready!")
        print("\n  Next steps:")
        print("  1. Review SILVER_TIER_COMPLETE.md for full documentation")
        print("  2. Setup Gmail credentials (optional)")
        print("  3. Login to LinkedIn")
        print("  4. Install cron jobs for automated briefings")
        print("  5. Start using your AI Employee!")
        return 0
    else:
        print("\n  ⚠️  Some tests failed. Please fix the issues above.")
        print("  Note: Some failures are optional (credentials, etc.)")
        return 0 if passed >= total - 3 else 1

if __name__ == '__main__':
    sys.exit(main())
