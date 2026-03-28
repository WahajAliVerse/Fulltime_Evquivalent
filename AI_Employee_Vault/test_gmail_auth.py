#!/usr/bin/env python3
"""
test_gmail_auth.py - Test Gmail Authentication

This script helps you authenticate with Gmail API and generate the token.json file.

Usage:
    python3 test_gmail_auth.py /path/to/credentials.json
    python3 test_gmail_auth.py  # Uses default path
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Check dependencies
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    DEPENDENCIES_OK = True
except ImportError as e:
    print(f"❌ Missing dependencies: {e}")
    print("\nInstall with:")
    print("  pip3 install google-api-python-client google-auth-httplib2 google-auth-oauthlib --break-system-packages")
    sys.exit(1)


def test_gmail_auth(credentials_path: str, token_path: str = None):
    """
    Test Gmail authentication and generate token.json
    
    Args:
        credentials_path: Path to credentials.json
        token_path: Path to store token.json (default: same folder as credentials)
    """
    
    print("=" * 60)
    print("  Gmail Authentication Test")
    print("=" * 60)
    print()
    
    # Paths
    credentials_file = Path(credentials_path)
    
    if token_path:
        token_file = Path(token_path)
    else:
        token_file = credentials_file.parent / 'token.json'
    
    # Scopes for Gmail API
    SCOPES = [
        'https://www.googleapis.com/auth/gmail_readonly',
        'https://www.googleapis.com/auth/gmail_send',
        'https://www.googleapis.com/auth/gmail.modify'
    ]
    
    # Step 1: Check credentials file
    print("📄 Step 1: Checking credentials file...")
    if not credentials_file.exists():
        print(f"   ❌ Credentials file not found: {credentials_file}")
        print("\n💡 How to get credentials:")
        print("   1. Go to: https://console.cloud.google.com/")
        print("   2. Create a new project or select existing")
        print("   3. Enable Gmail API")
        print("   4. Go to Credentials → Create Credentials → OAuth 2.0 Client ID")
        print("   5. Application type: Desktop app")
        print("   6. Download credentials.json")
        print("   7. Copy to your credentials folder")
        return False
    
    print(f"   ✅ Found: {credentials_file}")
    
    # Verify it's valid JSON
    try:
        with open(credentials_file, 'r') as f:
            creds_data = json.load(f)
            print(f"   ✅ Valid JSON format")
            
            # Check structure
            if 'installed' in creds_data:
                print(f"   ✅ OAuth credentials detected")
                if 'client_id' in creds_data['installed']:
                    client_id = creds_data['installed']['client_id']
                    print(f"   Client ID: {client_id[:20]}...")
            elif 'web' in creds_data:
                print(f"   ⚠️  Web app credentials detected (should be Desktop app)")
            else:
                print(f"   ⚠️  Unknown credentials format")
    except json.JSONDecodeError as e:
        print(f"   ❌ Invalid JSON: {e}")
        return False
    
    print()
    
    # Step 2: Check for existing token
    print("📄 Step 2: Checking for existing token...")
    if token_file.exists():
        print(f"   ⚠️  Token file already exists: {token_file}")
        try:
            # Try to load existing token
            creds = Credentials.from_authorized_user_file(token_file, SCOPES)
            if creds.valid:
                print(f"   ✅ Existing token is valid")
                print(f"   Token expires: {creds.expiry}")
                
                # Test if token works
                print()
                print("📄 Step 3: Testing existing token...")
                try:
                    service = build('gmail', 'v1', credentials=creds)
                    results = service.users().labels().list(userId='me').execute()
                    labels = results.get('labels', [])
                    print(f"   ✅ Token works! Found {len(labels)} Gmail labels")
                    
                    # Show some labels
                    for label in labels[:5]:
                        print(f"      - {label['name']}")
                    
                    print()
                    print("=" * 60)
                    print("  ✅ SUCCESS! Gmail authentication is working!")
                    print("=" * 60)
                    print()
                    print(f"Token file: {token_file}")
                    print()
                    print("Next steps:")
                    print("  1. Set GMAIL_CREDENTIALS in .env:")
                    print(f"     GMAIL_CREDENTIALS={credentials_file}")
                    print("  2. Set GMAIL_TOKEN in .env:")
                    print(f"     GMAIL_TOKEN={token_file}")
                    print("  3. Run Gmail watcher:")
                    print("     python3 scripts/gmail_watcher.py .")
                    return True
                    
                except Exception as e:
                    print(f"   ❌ Token test failed: {e}")
                    print("   Will attempt re-authentication...")
            else:
                print(f"   ⚠️  Existing token is invalid or expired")
        except Exception as e:
            print(f"   ❌ Error loading token: {e}")
    else:
        print(f"   ℹ️  No existing token (will create new one)")
    
    print()
    
    # Step 3: OAuth Authentication
    print("📄 Step 3: Starting OAuth authentication...")
    print()
    print("   ℹ️  This will open a browser window.")
    print("   ℹ️  You'll be asked to sign in to Google and grant permissions.")
    print()
    print("   Press Enter to continue...", end='')
    input()
    
    try:
        # Create OAuth flow
        print("   🔄 Opening browser for authentication...")
        flow = InstalledAppFlow.from_client_secrets_file(
            credentials_file, SCOPES
        )
        
        # Run local server for OAuth callback
        creds = flow.run_local_server(
            port=0,  # Auto-select available port
            open_browser=True,
            authorization_prompt_message=(
                '\n📋 Please paste the authorization code here:\n   '
            ),
            success_message=(
                '\n✅ Authentication successful!\n'
                'You can close this browser window and return to the terminal.\n'
            )
        )
        
        print()
        print("   ✅ Authentication successful!")
        print()
        
        # Save token
        print("📄 Step 4: Saving token...")
        token_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(token_file, 'w') as f:
            f.write(creds.to_json())
        
        print(f"   ✅ Token saved to: {token_file}")
        print()
        
        # Test the token
        print("📄 Step 5: Testing token...")
        try:
            service = build('gmail', 'v1', credentials=creds)
            results = service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])
            print(f"   ✅ Token works! Found {len(labels)} Gmail labels")
            
            # Get profile
            profile = service.users().getProfile(userId='me').execute()
            print(f"   ✅ Logged in as: {profile.get('emailAddress', 'Unknown')}")
            
        except Exception as e:
            print(f"   ⚠️  Token saved but test failed: {e}")
        
        print()
        print("=" * 60)
        print("  ✅ SUCCESS! Gmail authentication complete!")
        print("=" * 60)
        print()
        print(f"Token file: {token_file}")
        print()
        print("Next steps:")
        print("  1. Set GMAIL_CREDENTIALS in .env:")
        print(f"     GMAIL_CREDENTIALS={credentials_file}")
        print("  2. Set GMAIL_TOKEN in .env:")
        print(f"     GMAIL_TOKEN={token_file}")
        print("  3. Run Gmail watcher:")
        print("     python3 scripts/gmail_watcher.py .")
        print()
        
        return True
        
    except Exception as e:
        print()
        print("=" * 60)
        print("  ❌ Authentication Failed")
        print("=" * 60)
        print()
        print(f"Error: {e}")
        print()
        print("Troubleshooting:")
        print("  1. Make sure credentials.json is valid")
        print("  2. Make sure Gmail API is enabled in Google Cloud Console")
        print("  3. Make sure OAuth consent screen is configured")
        print("  4. Try deleting token.json and running again")
        print()
        return False


def main():
    """Main entry point"""
    # Parse arguments
    if len(sys.argv) > 1:
        credentials_path = sys.argv[1]
    else:
        # Default paths to try
        default_paths = [
            'credentials/credentials.json',
            '../credentials/credentials.json',
            'credentials.json',
        ]
        
        credentials_path = None
        for path in default_paths:
            if Path(path).exists():
                credentials_path = path
                break
        
        if not credentials_path:
            print("❌ No credentials.json found!")
            print()
            print("Please specify the path:")
            print(f"  python3 {sys.argv[0]} /path/to/credentials.json")
            print()
            print("Or place credentials.json in one of these locations:")
            for path in default_paths:
                print(f"  - {path}")
            sys.exit(1)
    
    # Run authentication
    success = test_gmail_auth(credentials_path)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
