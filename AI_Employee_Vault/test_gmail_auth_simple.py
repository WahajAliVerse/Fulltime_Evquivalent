#!/usr/bin/env python3
"""
test_gmail_auth_simple.py - Simple Gmail Authentication

This script uses a simpler approach with automatic local server.

Usage:
    python3 test_gmail_auth_simple.py /path/to/credentials.json
"""

import os
import sys
import json
from pathlib import Path
import webbrowser
import http.server
import socketserver
import threading
from urllib.parse import urlparse, parse_qs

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


class AuthCallbackHandler(http.server.SimpleHTTPRequestHandler):
    """Handle OAuth callback"""
    
    auth_code = None
    error = None
    
    def do_GET(self):
        # Parse the query parameters
        query_components = parse_qs(urlparse(self.path).query)
        
        if 'code' in query_components:
            self.auth_code = query_components['code'][0]
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
            <html>
            <head><title>Success!</title></head>
            <body>
                <h1 style="color: green;">✅ Authentication Successful!</h1>
                <p>You can close this window and return to the terminal.</p>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
        elif 'error' in query_components:
            self.error = query_components['error'][0]
            self.send_response(400)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
            <html>
            <head><title>Error</title></head>
            <body>
                <h1 style="color: red;">❌ Authentication Failed</h1>
                <p>Error: """ + self.error + """</p>
                <p>You can close this window.</p>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Suppress logging
        pass


def test_gmail_auth_simple(credentials_path: str, token_path: str = None):
    """
    Test Gmail authentication with simple local server.
    """
    
    print("=" * 60)
    print("  Gmail Authentication (Simple Version)")
    print("=" * 60)
    print()
    
    # Paths
    credentials_file = Path(credentials_path)
    
    if token_path:
        token_file = Path(token_path)
    else:
        token_file = credentials_file.parent / 'token.json'
    
    # Scopes
    SCOPES = [
        'https://www.googleapis.com/auth/gmail_readonly',
        'https://www.googleapis.com/auth/gmail_send',
        'https://www.googleapis.com/auth/gmail.modify'
    ]
    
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
    print("📄 Step 3: Starting authentication...")
    
    try:
        # Create flow with localhost redirect
        flow = Flow.from_client_config(
            client_config,
            scopes=SCOPES,
            redirect_uri='http://localhost:8080'
        )
        
        # Generate authorization URL
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )
        
        print(f"   ✅ Authorization URL created")
        print()
        
    except Exception as e:
        print(f"   ❌ Error creating flow: {e}")
        return False
    
    # Step 4: Start local server
    print("📄 Step 4: Starting local server...")
    
    # Create a local server to catch the callback
    PORT = 8080
    
    try:
        with socketserver.TCPServer(("", PORT), AuthCallbackHandler) as httpd:
            # Open browser
            print(f"   ✅ Local server started on port {PORT}")
            print()
            print("📄 Step 5: Opening browser...")
            print(f"   Opening: {auth_url}")
            print()
            
            # Open browser in a separate thread
            webbrowser.open(auth_url)
            
            print("📄 Step 6: Waiting for authorization...")
            print("   (Browser should have opened - if not, copy this URL:")
            print(f"   {auth_url}")
            print("   )")
            print()
            print("   Please complete authentication in your browser...")
            print("   (Press Ctrl+C to cancel)")
            print()
            
            # Handle requests until we get the code
            httpd.handle_request()
            
            # Check if we got the code
            if AuthCallbackHandler.auth_code:
                print("   ✅ Authorization code received!")
                print()
                
                # Exchange code for token
                print("📄 Step 7: Exchanging code for token...")
                
                flow.fetch_token(code=AuthCallbackHandler.auth_code)
                creds = flow.credentials
                
                print(f"   ✅ Token obtained!")
                print()
                
                # Save token
                print("📄 Step 8: Saving token...")
                token_file.parent.mkdir(parents=True, exist_ok=True)
                
                with open(token_file, 'w') as f:
                    f.write(creds.to_json())
                
                print(f"   ✅ Token saved to: {token_file}")
                print()
                
                # Test the token
                print("📄 Step 9: Testing token...")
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
                    return True
            
            elif AuthCallbackHandler.error:
                print(f"   ❌ Authentication error: {AuthCallbackHandler.error}")
                return False
            else:
                print("   ❌ No authorization code received")
                return False
                
    except OSError as e:
        print(f"   ❌ Could not start server on port {PORT}: {e}")
        print()
        print("   Try this alternative approach:")
        print(f"   1. Open this URL manually: {auth_url}")
        print("   2. Complete authentication")
        print("   3. Copy the redirect URL from browser")
        print("   4. Run: python3 test_gmail_auth_fixed.py")
        return False
    
    except KeyboardInterrupt:
        print("\n   ❌ Authentication cancelled")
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
            print("Usage: python3 test_gmail_auth_simple.py /path/to/credentials.json")
            sys.exit(1)
    
    success = test_gmail_auth_simple(credentials_path)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
