#!/usr/bin/env python3
"""
test_gmail_auth_fixed.py - Fixed Gmail Authentication (redirect_uri_mismatch fix)

This script uses manual authorization code flow to avoid redirect_uri_mismatch errors.

Usage:
    python3 test_gmail_auth_fixed.py /path/to/credentials.json
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Check dependencies
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import Flow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    DEPENDENCIES_OK = True
except ImportError as e:
    print(f"❌ Missing dependencies: {e}")
    print("\nInstall with:")
    print("  pip3 install google-api-python-client google-auth-httplib2 google-auth-oauthlib --break-system-packages")
    sys.exit(1)


def test_gmail_auth_manual(credentials_path: str, token_path: str = None):
    """
    Test Gmail authentication with manual authorization code flow.
    
    Args:
        credentials_path: Path to credentials.json
        token_path: Path to store token.json
    """
    
    print("=" * 60)
    print("  Gmail Authentication (Fixed Version)")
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
    
    # Use localhost redirect URI (works for desktop apps)
    REDIRECT_URI = 'http://localhost:8080'
    
    # Step 1: Check credentials
    print("📄 Step 1: Checking credentials...")
    if not credentials_file.exists():
        print(f"   ❌ Credentials file not found: {credentials_file}")
        return False
    
    print(f"   ✅ Found: {credentials_file}")
    
    # Load credentials
    try:
        with open(credentials_file, 'r') as f:
            creds_data = json.load(f)
        
        if 'installed' in creds_data:
            client_config = {'installed': creds_data['installed']}
        elif 'web' in creds_data:
            client_config = {'web': creds_data['web']}
        else:
            print("   ❌ Invalid credentials format")
            return False
            
        print(f"   ✅ Valid credentials loaded")
    except Exception as e:
        print(f"   ❌ Error loading credentials: {e}")
        return False
    
    print()
    
    # Step 2: Check existing token
    print("📄 Step 2: Checking for existing token...")
    if token_file.exists():
        print(f"   ⚠️  Token exists: {token_file}")
        print("   Delete it to re-authenticate: rm credentials/token.json")
        return False
    else:
        print(f"   ℹ️  Will create new token")
    
    print()
    
    # Step 3: Create OAuth flow
    print("📄 Step 3: Creating authorization URL...")
    
    try:
        flow = Flow.from_client_config(
            client_config,
            scopes=SCOPES,
            redirect_uri=REDIRECT_URI
        )
        
        # Generate authorization URL
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'  # Always show consent screen
        )
        
        print(f"   ✅ Authorization URL created")
        print()
        
    except Exception as e:
        print(f"   ❌ Error creating flow: {e}")
        print()
        print("   💡 Make sure your credentials.json is valid")
        print("   💡 Make sure Gmail API is enabled in Google Cloud Console")
        return False
    
    # Step 4: Manual authorization
    print("📄 Step 4: Authorize the application")
    print()
    print("=" * 60)
    print("  IMPORTANT: Follow these steps:")
    print("=" * 60)
    print()
    print("  1. Open this URL in your browser:")
    print(f"     {auth_url}")
    print()
    print("  2. Sign in to your Google account")
    print("  3. Grant the requested permissions")
    print("  4. You will be redirected to a page that may show an error")
    print("     This is NORMAL - just copy the URL from your browser")
    print("  5. Copy the entire URL (it will be very long)")
    print("  6. Paste it back in this terminal")
    print()
    print("=" * 60)
    print()
    
    # Get authorization code from user
    while True:
        print("Paste the redirect URL here (or 'q' to quit):")
        redirect_response = input("   > ").strip()
        
        if redirect_response.lower() == 'q':
            print("   ❌ Authentication cancelled")
            return False
        
        if not redirect_response:
            print("   ❌ Empty input, please paste the URL")
            continue
        
        # Try to extract authorization code
        try:
            # The URL will contain 'code=' parameter
            if 'code=' in redirect_response:
                # Extract the code
                code_start = redirect_response.find('code=') + 5
                code_end = redirect_response.find('&', code_start)
                if code_end == -1:
                    code_end = len(redirect_response)
                
                auth_code = redirect_response[code_start:code_end]
                
                print(f"   ✅ Authorization code extracted")
                print()
                
                # Exchange code for token
                print("📄 Step 5: Exchanging code for token...")
                
                flow.fetch_token(code=auth_code)
                
                # Get credentials
                creds = flow.credentials
                
                print(f"   ✅ Token obtained!")
                print(f"   Token expires: {creds.expiry}")
                print()
                
                # Save token
                print("📄 Step 6: Saving token...")
                token_file.parent.mkdir(parents=True, exist_ok=True)
                
                with open(token_file, 'w') as f:
                    f.write(creds.to_json())
                
                print(f"   ✅ Token saved to: {token_file}")
                print()
                
                # Test the token
                print("📄 Step 7: Testing token...")
                try:
                    service = build('gmail', 'v1', credentials=creds)
                    profile = service.users().getProfile(userId='me').execute()
                    email = profile.get('emailAddress', 'Unknown')
                    
                    results = service.users().labels().list(userId='me').execute()
                    labels = results.get('labels', [])
                    
                    print(f"   ✅ SUCCESS!")
                    print(f"   Logged in as: {email}")
                    print(f"   Found {len(labels)} Gmail labels")
                    
                    print()
                    print("=" * 60)
                    print("  ✅ Gmail Authentication Complete!")
                    print("=" * 60)
                    print()
                    print("Next steps:")
                    print(f"  1. Add to your .env file:")
                    print(f"     GMAIL_CREDENTIALS={credentials_file}")
                    print(f"     GMAIL_TOKEN={token_file}")
                    print()
                    print(f"  2. Test Gmail watcher:")
                    print(f"     python3 scripts/gmail_watcher.py .")
                    print()
                    
                    return True
                    
                except Exception as e:
                    print(f"   ⚠️  Token saved but test failed: {e}")
                    print("   You can still try using the Gmail watcher")
                    return True
            
            else:
                print("   ❌ Could not find authorization code in URL")
                print("   Make sure you copied the full redirect URL")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
            print("   Try again, or press 'q' to quit")
            continue
    
    return False


def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        credentials_path = sys.argv[1]
    else:
        # Try default paths
        default_paths = [
            'credentials/credentials.json',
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
            print("Usage: python3 test_gmail_auth_fixed.py /path/to/credentials.json")
            sys.exit(1)
    
    success = test_gmail_auth_manual(credentials_path)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
