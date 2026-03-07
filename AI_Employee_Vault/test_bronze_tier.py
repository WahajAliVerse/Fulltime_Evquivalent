#!/usr/bin/env python3
"""
test_bronze_tier.py - Test script for Bronze Tier functionality

This script verifies that all Bronze Tier components are working correctly.

Usage:
    python3 test_bronze_tier.py
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Add scripts directory to path
scripts_dir = Path(__file__).parent / 'scripts'
sys.path.insert(0, str(scripts_dir))

def test_folder_structure():
    """Test that all required folders exist"""
    print("\n📁 Testing Folder Structure...")
    
    required_folders = [
        'Inbox',
        'Needs_Action',
        'Done',
        'Plans',
        'Pending_Approval',
        'Approved',
        'Rejected',
        'Logs',
        'Accounting',
        'Briefings',
        'In_Progress',
        'Updates',
        'Signals',
        'Drop'
    ]
    
    all_exist = True
    for folder in required_folders:
        folder_path = Path(__file__).parent / folder
        if folder_path.exists() and folder_path.is_dir():
            print(f"   ✅ {folder}/")
        else:
            print(f"   ❌ {folder}/ - MISSING")
            all_exist = False
    
    return all_exist

def test_core_files():
    """Test that all required files exist"""
    print("\n📄 Testing Core Files...")
    
    required_files = [
        'Dashboard.md',
        'Company_Handbook.md',
        'Business_Goals.md',
        'README.md'
    ]
    
    all_exist = True
    for file in required_files:
        file_path = Path(__file__).parent / file
        if file_path.exists():
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} - MISSING")
            all_exist = False
    
    return all_exist

def test_scripts():
    """Test that all scripts can be imported"""
    print("\n🔧 Testing Scripts...")
    
    try:
        import base_watcher
        print("   ✅ base_watcher.py")
    except ImportError as e:
        print(f"   ❌ base_watcher.py - {e}")
        return False
    
    try:
        import filesystem_watcher
        print("   ✅ filesystem_watcher.py")
    except ImportError as e:
        print(f"   ❌ filesystem_watcher.py - {e}")
        return False
    
    try:
        import orchestrator
        print("   ✅ orchestrator.py")
    except ImportError as e:
        print(f"   ❌ orchestrator.py - {e}")
        return False
    
    try:
        import ralph_wiggum
        print("   ✅ ralph_wiggum.py")
    except ImportError as e:
        print(f"   ❌ ralph_wiggum.py - {e}")
        return False
    
    return True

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

def test_file_drop():
    """Test file drop functionality"""
    print("\n📥 Testing File Drop...")
    
    drop_folder = Path(__file__).parent / 'Drop'
    drop_folder.mkdir(parents=True, exist_ok=True)
    
    # Create a test file
    test_file = drop_folder / 'test_bronze_tier.txt'
    test_content = f"Test file created at {datetime.now().isoformat()}"
    test_file.write_text(test_content)
    
    if test_file.exists():
        print(f"   ✅ Test file created: {test_file.name}")
        
        # Clean up
        test_file.unlink()
        print(f"   ✅ Test file cleaned up")
        return True
    else:
        print(f"   ❌ Failed to create test file")
        return False

def test_watcher_instantiation():
    """Test that watchers can be instantiated"""
    print("\n👁️ Testing Watcher Instantiation...")
    
    try:
        from filesystem_watcher import FilesystemWatcher
        
        vault_path = str(Path(__file__).parent)
        watcher = FilesystemWatcher(vault_path)
        
        print(f"   ✅ FilesystemWatcher instantiated")
        print(f"      Drop folder: {watcher.drop_folder}")
        print(f"      Check interval: {watcher.check_interval}s")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_orchestrator_instantiation():
    """Test that orchestrator can be instantiated"""
    print("\n🎼 Testing Orchestrator Instantiation...")
    
    try:
        from orchestrator import Orchestrator
        
        vault_path = str(Path(__file__).parent)
        orchestrator = Orchestrator(vault_path)
        
        print(f"   ✅ Orchestrator instantiated")
        print(f"      Vault: {orchestrator.vault_path}")
        print(f"      Model: {orchestrator.claude_model}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("  🧪 Bronze Tier Test Suite")
    print("  Personal AI Employee")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Folder Structure", test_folder_structure()))
    results.append(("Core Files", test_core_files()))
    results.append(("Scripts", test_scripts()))
    results.append(("Claude Code", test_claude_code()))
    results.append(("File Drop", test_file_drop()))
    results.append(("Watcher Instantiation", test_watcher_instantiation()))
    results.append(("Orchestrator Instantiation", test_orchestrator_instantiation()))
    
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
    
    if passed == total:
        print("\n  🎉 All tests passed! Bronze Tier is ready.")
        print("\n  Next steps:")
        print("  1. Open the vault in Obsidian")
        print("  2. Review Dashboard.md, Company_Handbook.md, Business_Goals.md")
        print("  3. Run: ./start_ai_employee.sh")
        print("  4. Drop a file in the Drop/ folder to test")
        return 0
    else:
        print("\n  ⚠️  Some tests failed. Please fix the issues above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
