"""
gmail_watcher.py - Monitor Gmail for new important emails

This watcher uses the Gmail API to monitor for new unread important emails.
When detected, it creates action files in the Needs_Action folder for Claude to process.

Setup Instructions:
1. Go to Google Cloud Console: https://console.cloud.google.com/
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials.json to the credentials/ folder
6. Run this script once to authorize

Usage:
    python gmail_watcher.py /path/to/vault /path/to/credentials.json

Or with defaults:
    python gmail_watcher.py
"""

import sys
import os
import base64
from pathlib import Path
from datetime import datetime
from email import message_from_bytes
from base_watcher import BaseWatcher

# Gmail API dependencies
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GMAIL_AVAILABLE = True
except ImportError as e:
    GMAIL_AVAILABLE = False
    print(f"Note: Gmail API dependencies not installed: {e}")
    print("Install with: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")


class GmailWatcher(BaseWatcher):
    """Watcher for monitoring Gmail for new important emails"""

    # Gmail API scopes - Using gmail.modify which includes read, send, modify
    # This matches the scope used in test_gmail_auth_final.py
    SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
    
    def __init__(self, vault_path: str, credentials_path: str = None, 
                 token_path: str = None, check_interval: int = 120):
        """
        Initialize the Gmail watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            credentials_path: Path to OAuth credentials JSON (default: credentials/credentials.json)
            token_path: Path to store token (default: credentials/token.json)
            check_interval: Seconds between checks (default: 120)
        """
        super().__init__(vault_path, check_interval)
        
        # Setup credentials paths
        if credentials_path:
            self.credentials_path = Path(credentials_path)
        else:
            self.credentials_path = self.vault_path / 'credentials' / 'credentials.json'
        
        if token_path:
            self.token_path = Path(token_path)
        else:
            self.token_path = self.vault_path / 'credentials' / 'token.json'
        
        # Ensure credentials directory exists
        self.credentials_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Gmail service
        self.service = None
        self.label_ids = {}
        
        # Load or create credentials
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API"""
        if not GMAIL_AVAILABLE:
            self.logger.warning('Gmail API not available, watcher will not function')
            return
        
        creds = None
        
        # Load existing token
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(
                    self.token_path, self.SCOPES
                )
                self.logger.info('Loaded existing credentials')
            except Exception as e:
                self.logger.warning(f'Could not load token: {e}')
                creds = None
        
        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    self.logger.info('Refreshed credentials')
                except Exception as e:
                    self.logger.warning(f'Could not refresh: {e}')
                    creds = None
            
            if not creds and self.credentials_path.exists():
                # Run OAuth flow
                try:
                    self.logger.info('Starting OAuth flow...')
                    self.logger.info(f'Credentials file: {self.credentials_path}')
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, self.SCOPES
                    )
                    creds = flow.run_local_server(port=0, open_browser=False)
                    self.logger.info('OAuth flow completed')
                    
                    # Save credentials
                    with open(self.token_path, 'w') as f:
                        f.write(creds.to_json())
                    self.logger.info(f'Saved token to: {self.token_path}')
                    
                except Exception as e:
                    self.logger.error(f'OAuth flow failed: {e}')
                    self.logger.info('Manual setup required:')
                    self.logger.info('1. Download credentials.json from Google Cloud Console')
                    self.logger.info('2. Place in credentials/ folder')
                    self.logger.info('3. Run: python -m google_auth_oauthlib.flow from credentials folder')
                    creds = None
        
        if creds:
            try:
                self.service = build('gmail', 'v1', credentials=creds)
                self.logger.info('Gmail service initialized')
                
                # Get label IDs
                self._load_label_ids()
                
            except Exception as e:
                self.logger.error(f'Could not build Gmail service: {e}')
                self.service = None
        else:
            self.logger.warning('No valid credentials, Gmail watcher will not function')
            self.logger.info(f'Expected credentials at: {self.credentials_path}')
            self.service = None
    
    def _load_label_ids(self):
        """Load Gmail label IDs"""
        try:
            results = self.service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])
            
            for label in labels:
                self.label_ids[label['name']] = label['id']
            
            self.logger.info(f'Loaded {len(self.label_ids)} Gmail labels')
            
        except Exception as e:
            self.logger.error(f'Could not load labels: {e}')
    
    def _decode_message(self, message: dict) -> dict:
        """
        Decode a Gmail message.

        Args:
            message: Gmail message dict

        Returns:
            Dict with from, to, subject, date, body
        """
        try:
            # Check if message has required fields
            if 'payload' not in message:
                # Try to get metadata from snippet
                return {
                    'id': message['id'],
                    'threadId': message.get('threadId', ''),
                    'from': 'Unknown',
                    'to': '',
                    'subject': 'Unknown',
                    'date': '',
                    'body': message.get('snippet', 'No content available'),
                    'snippet': message.get('snippet', '')
                }

            # Try to get raw message if available
            if 'raw' in message:
                raw_message = base64.urlsafe_b64decode(message['raw'])
                msg_bytes = message_from_bytes(raw_message)
            else:
                # Fallback to using snippet
                return {
                    'id': message['id'],
                    'threadId': message.get('threadId', ''),
                    'from': 'Unknown',
                    'to': '',
                    'subject': 'Unknown',
                    'date': '',
                    'body': message.get('snippet', 'No content available'),
                    'snippet': message.get('snippet', '')
                }

            # Extract headers
            headers = {h['name']: h['value'] for h in message['payload']['headers']}

            # Extract body
            body = ''
            if 'parts' in message['payload']:
                for part in message['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        if 'data' in part['body']:
                            body_data = base64.urlsafe_b64decode(part['body']['data'])
                            body = body_data.decode('utf-8', errors='replace')
                            break

            if not body and message['payload']['body'].get('data'):
                body_data = base64.urlsafe_b64decode(message['payload']['body']['data'])
                body = body_data.decode('utf-8', errors='replace')

            return {
                'id': message['id'],
                'threadId': message['threadId'],
                'from': headers.get('From', ''),
                'to': headers.get('To', ''),
                'subject': headers.get('Subject', 'No Subject'),
                'date': headers.get('Date', ''),
                'body': body,
                'snippet': message.get('snippet', '')
            }

        except Exception as e:
            self.logger.error(f'Error decoding message: {e}')
            return {
                'id': message['id'],
                'from': 'Unknown',
                'subject': 'Error decoding',
                'body': str(e)
            }
    
    def check_for_updates(self) -> list:
        """
        Check for new unread important emails.
        
        Returns:
            List of new message dicts
        """
        if not self.service:
            return []
        
        new_messages = []
        
        try:
            # Search for unread messages (optionally filter by important label)
            query = 'is:unread'
            
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=10
            ).execute()
            
            messages = results.get('messages', [])
            
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    # Get full message
                    full_message = self.service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='raw'
                    ).execute()
                    
                    # Decode message
                    decoded = self._decode_message(full_message)
                    new_messages.append(decoded)
                    
        except HttpError as e:
            if e.resp.status == 401:
                self.logger.warning('Authentication error, attempting re-auth')
                self._authenticate()
            else:
                self.logger.error(f'Gmail API error: {e}')
        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
        
        return new_messages
    
    def _determine_priority(self, message: dict) -> str:
        """
        Determine message priority based on content.
        
        Args:
            message: Decoded message dict
            
        Returns:
            Priority level: high, normal, low
        """
        high_priority_keywords = [
            'urgent', 'asap', 'immediate', 'emergency',
            'invoice', 'payment', 'due', 'overdue',
            'important', 'action required', 'deadline'
        ]
        
        subject_lower = message.get('subject', '').lower()
        body_lower = message.get('body', '').lower()
        
        for keyword in high_priority_keywords:
            if keyword in subject_lower or keyword in body_lower:
                return 'high'
        
        return 'normal'
    
    def _extract_suggested_actions(self, message: dict) -> list:
        """
        Extract suggested actions from message content.
        
        Args:
            message: Decoded message dict
            
        Returns:
            List of suggested action strings
        """
        actions = []
        
        subject_lower = message.get('subject', '').lower()
        body_lower = message.get('body', '').lower()
        
        if 'invoice' in subject_lower or 'invoice' in body_lower:
            actions.append('Review invoice and process payment')
            actions.append('Verify invoice details')
        
        if 'question' in subject_lower or 'question' in body_lower:
            actions.append('Reply to sender with answer')
        
        if 'meeting' in subject_lower or 'meeting' in body_lower:
            actions.append('Check calendar availability')
            actions.append('Respond to meeting invitation')
        
        if 'payment' in subject_lower or 'payment' in body_lower:
            actions.append('Process payment request')
            actions.append('Verify payment details')
        
        if not actions:
            actions.append('Review email content')
            actions.append('Determine if action is needed')
        
        return actions
    
    def create_action_file(self, item) -> Path:
        """
        Create a .md action file for the email.
        
        Args:
            item: Decoded email dict
            
        Returns:
            Path to the created action file
        """
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_subject = item.get('subject', 'No Subject')[:50].replace(' ', '_')
        safe_from = item.get('from', 'Unknown').replace(' ', '_').replace('@', '_at_')[:30]
        
        filename = f'EMAIL_{timestamp}_{safe_from}_{safe_subject}.md'
        filepath = self.needs_action / filename
        
        # Determine priority and actions
        priority = self._determine_priority(item)
        suggested_actions = self._extract_suggested_actions(item)
        
        # Create content
        content = f'''---
type: email
message_id: {item.get('id', 'unknown')}
thread_id: {item.get('threadId', 'unknown')}
from: {item.get('from', 'Unknown')}
to: {item.get('to', '')}
subject: {item.get('subject', 'No Subject')}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
---

# 📧 Email Received

## Header Information
- **From**: {item.get('from', 'Unknown')}
- **To**: {item.get('to', '')}
- **Subject**: {item.get('subject', 'No Subject')}
- **Date**: {item.get('date', 'Unknown')}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Email Content

{item.get('body', 'No content available')}

---

## Suggested Actions
{chr(10).join(f'- [ ] {action}' for action in suggested_actions)}

## Reply Draft
<!-- AI Employee: Draft a reply here if needed -->

## Notes
<!-- Add any relevant notes or context here -->

---
*Automatically created by Gmail Watcher*
'''
        
        # Write file
        filepath.write_text(content)
        
        # Create metadata file
        self._create_metadata_file(filepath, {
            'type': 'email',
            'message_id': item.get('id'),
            'thread_id': item.get('threadId'),
            'from': item.get('from'),
            'subject': item.get('subject'),
            'priority': priority
        })
        
        # Mark as processed
        self.processed_ids.add(item['id'])
        
        self.logger.info(f'Created action file for email from {item.get("from", "Unknown")}')
        
        return filepath
    
    def mark_as_read(self, message_id: str):
        """
        Mark a Gmail message as read.
        
        Args:
            message_id: Gmail message ID
        """
        if not self.service:
            return
        
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            self.logger.info(f'Marked message {message_id} as read')
        except Exception as e:
            self.logger.error(f'Error marking message as read: {e}')


def main():
    """Main entry point"""
    if not GMAIL_AVAILABLE:
        print("Error: Gmail API dependencies not installed")
        print("Install with: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
        sys.exit(1)
    
    # Parse arguments
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = str(Path(__file__).parent.parent)
    
    if len(sys.argv) > 2:
        credentials_path = sys.argv[2]
    else:
        credentials_path = None
    
    # Check for credentials
    creds_path = Path(credentials_path) if credentials_path else Path(vault_path) / 'credentials' / 'credentials.json'
    
    if not creds_path.exists():
        print(f"\n⚠️  Gmail credentials not found at: {creds_path}")
        print("\n📋 Setup Instructions:")
        print("1. Go to: https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download credentials.json")
        print(f"6. Place in: {creds_path}")
        print("\nThen run this script again to authorize.")
        sys.exit(0)
    
    # Create and run watcher
    watcher = GmailWatcher(vault_path, str(creds_path))
    
    if watcher.service:
        print(f"\n✅ Gmail Watcher initialized successfully")
        print(f"   Vault: {vault_path}")
        print(f"   Check interval: {watcher.check_interval}s")
        print(f"   Press Ctrl+C to stop\n")
        watcher.run()
    else:
        print("\n❌ Gmail Watcher failed to initialize")
        print("   Check credentials and try again")
        sys.exit(1)


if __name__ == '__main__':
    main()
