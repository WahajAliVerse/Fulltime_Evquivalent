"""
whatsapp_watcher.py - Monitor WhatsApp for important messages

This watcher uses Playwright to automate WhatsApp Web and monitor for
new messages containing important keywords.

⚠️  WARNING: Be aware of WhatsApp's Terms of Service when using automation.
    Use at your own risk. Consider using the official WhatsApp Business API
    for production use.

Setup Instructions:
1. Install playwright: pip install playwright
2. Install browsers: playwright install chromium
3. Run this script once to authenticate with WhatsApp Web
4. Session will be saved for future runs

Usage:
    python whatsapp_watcher.py /path/to/vault /path/to/session_folder

Or with defaults:
    python whatsapp_watcher.py
"""

import sys
import os
import time
import hashlib
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher

# Playwright dependencies
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError as e:
    PLAYWRIGHT_AVAILABLE = False
    print(f"Note: Playwright not installed: {e}")
    print("Install with: pip install playwright")
    print("Then run: playwright install chromium")


class WhatsAppWatcher(BaseWatcher):
    """Watcher for monitoring WhatsApp Web for important messages"""
    
    # Keywords that indicate important messages
    IMPORTANT_KEYWORDS = [
        'urgent', 'asap', 'immediate', 'emergency',
        'invoice', 'payment', 'due', 'overdue', 'money',
        'important', 'action required', 'deadline',
        'help', 'question', 'call me', 'meeting',
        'tomorrow', 'today', 'now', ' ASAP '
    ]
    
    # Known contacts (for priority handling)
    KNOWN_CONTACTS_FILE = 'known_contacts.txt'
    
    def __init__(self, vault_path: str, session_path: str = None, 
                 check_interval: int = 60, headless: bool = True):
        """
        Initialize the WhatsApp watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session (default: credentials/whatsapp_session)
            check_interval: Seconds between checks (default: 60)
            headless: Run browser in headless mode (default: True)
        """
        super().__init__(vault_path, check_interval)
        
        # Setup session path
        if session_path:
            self.session_path = Path(session_path)
        else:
            self.session_path = self.vault_path / 'credentials' / 'whatsapp_session'
        
        self.session_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.headless = headless
        self.browser = None
        self.page = None
        self.context = None
        
        # Load known contacts
        self.known_contacts = self._load_known_contacts()
        
        # Track last messages to avoid duplicates
        self.last_messages = []
        self.max_last_messages = 50
        
        # WhatsApp Web URL
        self.whatsapp_url = 'https://web.whatsapp.com'
    
    def _load_known_contacts(self) -> set:
        """Load known contacts from file"""
        contacts_file = self.vault_path / self.KNOWN_CONTACTS_FILE
        contacts = set()
        
        if contacts_file.exists():
            try:
                content = contacts_file.read_text()
                for line in content.strip().split('\n'):
                    line = line.strip()
                    if line:
                        contacts.add(line.lower())
                self.logger.info(f'Loaded {len(contacts)} known contacts')
            except Exception as e:
                self.logger.warning(f'Could not load known contacts: {e}')
        
        return contacts
    
    def _save_known_contact(self, contact: str):
        """Save a new known contact"""
        contact_lower = contact.lower()
        if contact_lower not in self.known_contacts:
            self.known_contacts.add(contact_lower)
            
            contacts_file = self.vault_path / self.KNOWN_CONTACTS_FILE
            try:
                with open(contacts_file, 'a') as f:
                    f.write(f'{contact}\n')
            except Exception as e:
                self.logger.warning(f'Could not save contact: {e}')
    
    def _setup_browser(self):
        """Setup Playwright browser with WhatsApp Web"""
        if not PLAYWRIGHT_AVAILABLE:
            return False
        
        try:
            playwright = sync_playwright().start()
            
            # Launch browser with persistent context
            self.context = playwright.chromium.launch_persistent_context(
                str(self.session_path),
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-dev-shm-usage'
                ],
                viewport={'width': 1280, 'height': 720}
            )
            
            self.page = self.context.pages[0]
            
            # Navigate to WhatsApp Web
            self.logger.info('Navigating to WhatsApp Web...')
            self.page.goto(self.whatsapp_url, timeout=60000)
            
            # Wait for chat list to appear (indicates logged in)
            try:
                self.page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                self.logger.info('WhatsApp Web loaded successfully')
                return True
            except PlaywrightTimeout:
                self.logger.warning('WhatsApp Web not logged in yet')
                self.logger.info('Please scan QR code with WhatsApp mobile app')
                self.logger.info('Waiting up to 60 seconds for login...')
                
                try:
                    self.page.wait_for_selector('[data-testid="chat-list"]', timeout=60000)
                    self.logger.info('WhatsApp Web logged in successfully')
                    return True
                except PlaywrightTimeout:
                    self.logger.error('WhatsApp Web login timeout')
                    return False
                    
        except Exception as e:
            self.logger.error(f'Error setting up browser: {e}')
            return False
    
    def _is_logged_in(self) -> bool:
        """Check if WhatsApp Web is logged in"""
        if not self.page:
            return False
        
        try:
            # Check for chat list (indicates logged in)
            chat_list = self.page.query_selector('[data-testid="chat-list"]')
            return chat_list is not None
        except:
            return False
    
    def _refresh_page(self):
        """Refresh the WhatsApp Web page"""
        if self.page:
            try:
                self.page.reload()
                time.sleep(3)
            except Exception as e:
                self.logger.error(f'Error refreshing page: {e}')
    
    def _get_unread_chats(self) -> list:
        """
        Get list of chats with unread messages.
        
        Returns:
            List of dicts with chat info
        """
        if not self.page:
            return []
        
        chats = []
        
        try:
            # Find all chat elements with unread indicator
            unread_elements = self.page.query_selector_all(
                '[aria-label*="unread"], [data-testid="unread-mark"]'
            )
            
            for element in unread_elements:
                try:
                    # Get chat name/number
                    name_element = element.query_selector('[data-testid="chat-list"] > div > div:first-child')
                    if not name_element:
                        name_element = element
                    
                    chat_name = name_element.inner_text().strip()
                    
                    # Get last message preview
                    message_element = element.query_selector('[data-testid="chat-message"]')
                    if message_element:
                        last_message = message_element.inner_text().strip()
                    else:
                        # Try alternative selector
                        spans = element.query_selector_all('span')
                        last_message = spans[-1].inner_text().strip() if spans else ''
                    
                    # Check for important keywords
                    message_lower = last_message.lower()
                    is_important = any(kw in message_lower for kw in self.IMPORTANT_KEYWORDS)
                    
                    # Check if from known contact
                    is_known = any(contact in chat_name.lower() for contact in self.known_contacts)
                    
                    chats.append({
                        'name': chat_name,
                        'last_message': last_message,
                        'is_important': is_important,
                        'is_known_contact': is_known,
                        'priority': 'high' if (is_important or is_known) else 'normal'
                    })
                    
                except Exception as e:
                    self.logger.debug(f'Error parsing chat: {e}')
                    continue
                    
        except Exception as e:
            self.logger.error(f'Error getting unread chats: {e}')
        
        return chats
    
    def _generate_message_hash(self, chat_name: str, message: str) -> str:
        """Generate unique hash for a message"""
        content = f'{chat_name}:{message}'
        return hashlib.md5(content.encode()).hexdigest()
    
    def check_for_updates(self) -> list:
        """
        Check for new important WhatsApp messages.
        
        Returns:
            List of new message dicts
        """
        if not self.page:
            if not self._setup_browser():
                return []
        
        # Check if still logged in
        if not self._is_logged_in():
            self.logger.warning('Not logged in, attempting to refresh...')
            self._refresh_page()
            
            if not self._is_logged_in():
                self.logger.error('Still not logged in after refresh')
                return []
        
        new_messages = []
        
        try:
            # Get unread chats
            unread_chats = self._get_unread_chats()
            
            for chat in unread_chats:
                # Generate hash for this message
                msg_hash = self._generate_message_hash(chat['name'], chat['last_message'])
                
                # Check if we've seen this message
                if msg_hash not in self.processed_ids:
                    # Only process important messages or from known contacts
                    if chat['is_important'] or chat['is_known_contact']:
                        new_messages.append({
                            'chat_name': chat['name'],
                            'message': chat['last_message'],
                            'priority': chat['priority'],
                            'hash': msg_hash
                        })
                        
                        # Save known contact
                        self._save_known_contact(chat['name'])
                    
                    # Mark as processed (even if not important, to avoid re-checking)
                    self.processed_ids.add(msg_hash)
                    self.last_messages.append(msg_hash)
                    
                    # Keep last messages list bounded
                    if len(self.last_messages) > self.max_last_messages:
                        self.last_messages = self.last_messages[-self.max_last_messages:]
                        
        except Exception as e:
            self.logger.error(f'Error checking WhatsApp: {e}')
        
        return new_messages
    
    def create_action_file(self, item) -> Path:
        """
        Create a .md action file for the WhatsApp message.
        
        Args:
            item: Message dict with chat_name, message, priority
            
        Returns:
            Path to the created action file
        """
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = item['chat_name'].replace(' ', '_').replace('+', '_')[:30]
        
        filename = f'WHATSAPP_{timestamp}_{safe_name}.md'
        filepath = self.needs_action / filename
        
        # Create content
        content = f'''---
type: whatsapp
chat_name: {item['chat_name']}
received: {datetime.now().isoformat()}
priority: {item['priority']}
status: pending
---

# 💬 WhatsApp Message

## Message Information
- **From**: {item['chat_name']}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Priority**: {item['priority'].upper()}

## Message Content

> {item['message']}

---

## Suggested Actions
- [ ] Review message content
- [ ] Determine if response is needed
- [ ] Draft reply if necessary
- [ ] Mark as processed

## Reply Draft
<!-- AI Employee: Draft a reply here if needed -->
<!-- Keep in mind WhatsApp is informal, be concise -->

## Notes
<!-- Add any relevant notes or context here -->

---
*Automatically created by WhatsApp Watcher*
'''
        
        # Write file
        filepath.write_text(content)
        
        # Create metadata file
        self._create_metadata_file(filepath, {
            'type': 'whatsapp',
            'chat_name': item['chat_name'],
            'message_preview': item['message'][:100],
            'priority': item['priority'],
            'hash': item['hash']
        })
        
        self.logger.info(f'Created action file for WhatsApp from {item["chat_name"]}')
        
        return filepath
    
    def close(self):
        """Close browser connection"""
        if self.context:
            try:
                self.context.close()
                self.logger.info('Browser closed')
            except:
                pass
    
    def run(self):
        """Main run loop with proper cleanup"""
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Session path: {self.session_path}')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        
        try:
            # Initial browser setup
            if not self._setup_browser():
                self.logger.error('Failed to setup browser, exiting')
                return
            
            # Run parent class loop
            super().run()
            
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
            self.close()
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            self.close()
            raise


def main():
    """Main entry point"""
    if not PLAYWRIGHT_AVAILABLE:
        print("Error: Playwright not installed")
        print("Install with: pip install playwright")
        print("Then run: playwright install chromium")
        sys.exit(1)
    
    # Parse arguments
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = str(Path(__file__).parent.parent)
    
    if len(sys.argv) > 2:
        session_path = sys.argv[2]
    else:
        session_path = None
    
    # Create and run watcher
    watcher = WhatsAppWatcher(vault_path, session_path)
    
    print(f"\n✅ WhatsApp Watcher initialized")
    print(f"   Vault: {vault_path}")
    print(f"   Session: {watcher.session_path}")
    print(f"   Check interval: {watcher.check_interval}s")
    print(f"\n⚠️  If not logged in, a browser window will open")
    print(f"   Scan QR code with WhatsApp mobile app")
    print(f"   Press Ctrl+C to stop\n")
    
    watcher.run()


if __name__ == '__main__':
    main()
