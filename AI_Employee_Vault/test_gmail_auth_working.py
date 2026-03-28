#!/usr/bin/env python3
"""
test_gmail_auth_working.py - Working Gmail Authentication

This version has a fallback - if automatic redirect fails, you can manually paste the code.

Usage:
    python3 test_gmail_auth_working.py /path/to/credentials.json
"""

import os
import sys
import json
from pathlib import Path
import webbrowser
import socketserver
import http.server
from urllib.parse import urlparse, parse_qs
import threading
import time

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
        query_components = parse_qs(urlparse(self.path).query)
        
        if 'code' in query_components:
            self.auth_code = query_components['code'][0]
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
            <html>
            <head><title>Success!</title>
            <style>
                body { font-family: Arial; text-align: center; padding: 50px; background: #f0f0f0; }
                .success { background: #28a745; color: white; padding: 20px; border-radius: 10px; }
                h1 { color: #28a745; }
            </style>
            </head>
            <body>
                <div class="success">
                    <h1>✅ Authentication Successful!</h1>
                    <p>Authorization code received.</p>
                    <p><strong>You can close this window and return to the terminal.</strong></p>
                </div>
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
            <head><title>Error</title>
            <style>
                body { font-family: Arial; text-align: center; padding: 50px; }
                h1 { color: #dc3545; }
            </style>
            </head>
            <body>
                <h1>❌ Authentication Failed</h1>
                <p>Error: """ + self.error + """</p>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
        else:
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
            <html>
            <head><title>Authorization Received</title>
            <style>
                body { font-family: Arial; text-align: center; padding: 50px; }
                .info { background: #007bff; color: white; padding: 20px; border-radius: 10px; }
            </style>
            </head>
            <body>
                <div class="info">
                    <h1>📋 Authorization Received</h1>
                    <p>The authorization code has been captured.</p>
                    <p><strong>Return to the terminal to continue.</strong></p>
                </div>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
    
    def log_message(self, format, *args):
        pass


def test_gmail_auth(credentials_path: str, token_path: str = None):
    """Test Gmail authentication with manual fallback."""
    
    print("=" * 60)
    print("  Gmail Authentication (WORKING VERSION)")
    print("=" * 60)
    print()
    
    credentials_file = Path(credentials_path)
    
    if token_path:
        token_file = Path(token_path)
    else:
        token_file = credentials_file.parent / 'token.json'
    
    # Valid scope
    SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
    
    # Step 1
    print("📄 Step 1: Checking credentials...")
    if not credentials_file.exists():
        print(f"   ❌ Credentials file not found: {credentials_file}")
        return False
    
    print(f"   ✅ Found: {credentials_file}")
    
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
        print(f"   ❌ Error: {e}")
        return False
    
    print()
    
    # Step 2
    print("📄 Step 2: Checking for existing token...")
    if token_file.exists():
        print(f"   ⚠️  Token exists: {token_file}")
        print("   Delete it: rm credentials/token.json")
        return False
    else:
        print(f"   ℹ️  Will create new token")
    
    print()
    
    # Step 3
    print("📄 Step 3: Creating authorization URL...")
    
    try:
        flow = Flow.from_client_config(
            client_config,
            scopes=SCOPES,
            redirect_uri='http://localhost:8080'
        )
        
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )
        
        print(f"   ✅ Authorization URL created")
        print()
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Step 4
    print("📄 Step 4: Starting local server...")
    
    PORT = 8080
    
    try:
        with socketserver.TCPServer(("", PORT), AuthCallbackHandler) as httpd:
            httpd.socket.settimeout(5)  # Non-blocking
            
            print(f"   ✅ Local server started on port {PORT}")
            print()
            
            print("📄 Step 5: Opening browser...")
            print()
            print("   " + "=" * 50)
            print("   INSTRUCTIONS:")
            print("   " + "=" * 50)
            print("   1. Browser should open automatically")
            print("   2. If NOT, copy this URL and paste in browser:")
            print(f"   {auth_url}")
            print("   3. Sign in and grant permissions")
            print("   4. After success, return here")
            print("   " + "=" * 50)
            print()
            
            # Open browser
            opened = webbrowser.open(auth_url)
            
            if not opened:
                print("   ⚠️  Browser didn't open automatically")
                print("   Please copy the URL above and open manually")
            
            print("📄 Step 6: Waiting for authorization...")
            print()
            print("   (Waiting up to 60 seconds...)")
            print()
            
            # Wait for callback with timeout
            start_time = time.time()
            timeout = 60  # seconds
            
            while time.time() - start_time < timeout:
                try:
                    httpd.handle_request()
                    
                    if AuthCallbackHandler.auth_code:
                        break
                except:
                    pass
                
                time.sleep(0.5)
            
            # Check if we got the code
            if AuthCallbackHandler.auth_code:
                print("   ✅ Authorization code received!")
                print()
                
            else:
                print()
                print("   ⚠️  Automatic capture didn't work")
                print()
                print("📄 Step 6b: Manual authorization code entry")
                print()
                print("   Please copy the ENTIRE URL from your browser's address bar")
                print("   The URL will look like:")
                print("   http://localhost:8080/?code=YOUR_CODE_HERE&state=...")
                print()
                print("   Paste the FULL URL here (or 'q' to quit):")
                
                while True:
                    full_url = input("   > ").strip()
                    
                    if full_url.lower() == 'q':
                        print("   ❌ Cancelled")
                        return False
                    
                    if not full_url:
                        print("   Please paste the URL or 'q' to quit")
                        continue
                    
                    # Extract code from URL
                    if 'code=' in full_url:
                        # Find code start
                        code_start = full_url.find('code=') + 5
                        # Find code end (next & or end of string)
                        code_end = full_url.find('&', code_start)
                        if code_end == -1:
                            code_end = len(full_url)
                        
                        AuthCallbackHandler.auth_code = full_url[code_start:code_end]
                        print("   ✅ Code extracted from URL")
                        print()
                        break
                    else:
                        print("   ❌ Could not find 'code=' in URL")
                        print("   Please paste the full redirect URL")
    
    except OSError as e:
        print(f"   ❌ Could not start server: {e}")
        print()
        print("   Using manual mode...")
        print()
        print("   Open this URL in your browser:")
        print(f"   {auth_url}")
        print()
        print("   After authorization, copy the code from the URL")
        print("   (it will be after ?code=)")
        print()
        print("   Enter the authorization code:")
        
        code = input("   > ").strip()
        
        if not code or code.lower() == 'q':
            print("   ❌ Cancelled")
            return False
        
        AuthCallbackHandler.auth_code = code
        print("   ✅ Code received")
        print()
    
    # Step 7 - Exchange code for token
    print("📄 Step 7: Exchanging code for token...")
    
    try:
        flow.fetch_token(code=AuthCallbackHandler.auth_code)
        creds = flow.credentials
        
        print(f"   ✅ Token obtained!")
        print()
        
        # Step 8
        print("📄 Step 8: Saving token...")
        token_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(token_file, 'w') as f:
            f.write(creds.to_json())
        
        print(f"   ✅ Token saved to: {token_file}")
        print()
        
        # Step 9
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
            print("   You can still try the Gmail watcher")
            return True
            
    except Exception as e:
        print(f"   ❌ Error exchanging code: {e}")
        return False


def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        credentials_path = sys.argv[1]
    else:
        default_paths = ['credentials/credentials.json', 'credentials.json']
        
        credentials_path = None
        for path in default_paths:
            if Path(path).exists():
                credentials_path = path
                break
        
        if not credentials_path:
            print("❌ No credentials.json found!")
            print()
            print("Usage: python3 test_gmail_auth_working.py /path/to/credentials.json")
            sys.exit(1)
    
    success = test_gmail_auth(credentials_path)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
