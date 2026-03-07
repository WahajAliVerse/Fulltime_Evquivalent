#!/usr/bin/env python3
"""
linkedin_poster.py - Auto-post business updates to LinkedIn

This script creates and posts business updates to LinkedIn automatically.
It reads content from the vault, generates posts using Claude, and posts
them to LinkedIn via browser automation.

⚠️  WARNING: Be aware of LinkedIn's Terms of Service when using automation.
    Use at your own risk. Consider using the official LinkedIn API for
    production use.

Usage:
    python linkedin_poster.py /path/to/vault --draft    # Create draft post
    python linkedin_poster.py /path/to/vault --post     # Post to LinkedIn
    python linkedin_poster.py /path/to/vault --schedule # Schedule for later

Setup:
    1. Install: pip install playwright
    2. Install browsers: playwright install chromium
    3. Run once to authenticate: python linkedin_poster.py /path/to/vault --login
"""

import sys
import os
import json
import argparse
import time
import random
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import subprocess

# Playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class LinkedInPoster:
    """Post business updates to LinkedIn"""
    
    # Post templates for different occasions
    TEMPLATES = {
        'milestone': '''🎉 {milestone}

We're excited to share this achievement with our network!

#Milestone #Business #Growth''',
        
        'announcement': '''📢 Exciting News!

{announcement}

Stay tuned for more updates!

#Announcement #Business #News''',
        
        'weekly_update': '''📈 Weekly Business Update

This week we accomplished:
{achievements}

Looking forward to next week!

#WeeklyUpdate #Business #Progress''',
        
        'thought_leadership': '''💡 Thoughts on {topic}

{insights}

What are your thoughts on this?

#ThoughtLeadership #Industry #Insights''',
        
        'client_win': '''🏆 Client Success Story

We recently helped a client achieve {result}.

Proud of what we've accomplished together!

#ClientSuccess #Results #Partnership'''
    }
    
    def __init__(self, vault_path: str, session_path: str = None):
        self.vault_path = Path(vault_path)
        self.posts_folder = self.vault_path / 'Posts'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.done = self.vault_path / 'Done'
        
        # Session path
        if session_path:
            self.session_path = Path(session_path)
        else:
            self.session_path = self.vault_path / 'credentials' / 'linkedin_session'
        
        self.session_path.parent.mkdir(parents=True, exist_ok=True)
        self.posts_folder.mkdir(parents=True, exist_ok=True)
        
        # Browser state
        self.browser = None
        self.context = None
        self.page = None
        
        # LinkedIn URL
        self.linkedin_url = 'https://www.linkedin.com'
    
    def _setup_browser(self, headless: bool = True):
        """Setup Playwright browser"""
        if not PLAYWRIGHT_AVAILABLE:
            return False
        
        try:
            playwright = sync_playwright().start()
            
            self.context = playwright.chromium.launch_persistent_context(
                str(self.session_path),
                headless=headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-dev-shm-usage'
                ],
                viewport={'width': 1280, 'height': 720}
            )
            
            self.page = self.context.pages[0]
            
            return True
            
        except Exception as e:
            print(f"Error setting up browser: {e}")
            return False
    
    def _is_logged_in(self) -> bool:
        """Check if logged in to LinkedIn"""
        if not self.page:
            return False
        
        try:
            # Check for profile menu (indicates logged in)
            self.page.goto(self.linkedin_url, timeout=30000)
            time.sleep(3)
            
            # Look for profile icon or feed
            profile = self.page.query_selector('[data-testid="MeIcon"]')
            feed = self.page.query_selector('[data-testid="update-components"]')
            
            return profile is not None or feed is not None
            
        except:
            return False
    
    def login(self, headless: bool = False):
        """Login to LinkedIn interactively"""
        print("🔐 LinkedIn Login")
        print("   A browser window will open.")
        print("   Please log in to LinkedIn manually.")
        print("   Session will be saved for future use.\n")
        
        if not self._setup_browser(headless=False):
            print("❌ Failed to setup browser")
            return False
        
        try:
            self.page.goto(self.linkedin_url, timeout=60000)
            
            print("⏳ Waiting for login (up to 2 minutes)...")
            print("   Close the browser window when logged in.\n")
            
            # Wait for user to log in (max 2 minutes)
            for _ in range(120):
                if self._is_logged_in():
                    print("\n✅ Successfully logged in!")
                    print("   Session saved. You can now use --post or --draft.\n")
                    self.context.close()
                    return True
                time.sleep(1)
            
            print("\n⚠️  Login timeout. Please try again.")
            self.context.close()
            return False
            
        except Exception as e:
            print(f"❌ Error during login: {e}")
            if self.context:
                self.context.close()
            return False
    
    def generate_post_content(self, post_type: str = 'weekly_update', 
                             custom_data: dict = None) -> str:
        """
        Generate post content using Claude.
        
        Args:
            post_type: Type of post (milestone, announcement, weekly_update, etc.)
            custom_data: Custom data for the post
            
        Returns:
            Generated post content
        """
        # Get template
        template = self.TEMPLATES.get(post_type, self.TEMPLATES['announcement'])
        
        # Gather data from vault
        if post_type == 'weekly_update':
            achievements = self._get_weekly_achievements()
            content = template.format(achievements=achievements)
        elif post_type == 'milestone':
            milestone = custom_data.get('milestone', 'A new milestone reached') if custom_data else 'A new milestone reached'
            content = template.format(milestone=milestone)
        elif post_type == 'announcement':
            announcement = custom_data.get('announcement', 'Exciting news to share') if custom_data else 'Exciting news to share'
            content = template.format(announcement=announcement)
        else:
            content = template
        
        # Enhance with Claude
        try:
            prompt = f'''You are a professional social media manager. Improve this LinkedIn post:

{content}

Make it:
1. More engaging and authentic
2. Better formatted for LinkedIn (use emojis, line breaks)
3. Include relevant hashtags (3-5)
4. Keep it under 300 words
5. Add a call-to-action if appropriate

Return only the improved post content, no explanations.'''
            
            result = subprocess.run(
                ['claude', '--prompt', prompt],
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
                
        except Exception as e:
            pass
        
        return content
    
    def _get_weekly_achievements(self) -> str:
        """Get weekly achievements from vault"""
        achievements = []
        
        # Check Done folder for completed tasks
        done_folder = self.vault_path / 'Done'
        if done_folder.exists():
            now = datetime.now()
            week_ago = now - timedelta(days=7)
            
            count = 0
            for file_path in done_folder.iterdir():
                if file_path.is_file():
                    try:
                        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if mtime >= week_ago:
                            count += 1
                            # Get task type from filename or content
                            if 'email' in file_path.name.lower():
                                achievements.append("• Processed client communications")
                            elif 'invoice' in file_path.name.lower():
                                achievements.append("• Managed invoicing and payments")
                            else:
                                achievements.append(f"• Completed: {file_path.name[:50]}")
                            
                            if count >= 5:
                                break
                    except:
                        pass
        
        if not achievements:
            return "• Continued business operations\n• Client relationship management"
        
        return '\n'.join(achievements[:5])
    
    def create_draft_post(self, post_type: str = 'weekly_update', 
                         custom_data: dict = None) -> Path:
        """
        Create a draft post for review.
        
        Args:
            post_type: Type of post
            custom_data: Custom data for the post
            
        Returns:
            Path to draft post file
        """
        # Generate content
        content = self.generate_post_content(post_type, custom_data)
        
        # Create filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'LINKEDIN_DRAFT_{post_type}_{timestamp}.md'
        filepath = self.posts_folder / filename
        
        # Create content
        markdown = f'''---
type: linkedin_post
post_type: {post_type}
created: {datetime.now().isoformat()}
status: draft
platform: LinkedIn
---

# 📝 LinkedIn Post Draft

## Post Content

{content}

---

## Posting Instructions

1. Review the content above
2. Edit if necessary
3. Move to /Pending_Approval to schedule for posting
4. Or delete if not needed

## To Post Manually
1. Copy the post content
2. Go to linkedin.com
3. Click "Start a post"
4. Paste and customize
5. Post

---
*Created by AI Employee LinkedIn Poster*
'''
        
        filepath.write_text(markdown)
        
        print(f"✅ Draft post created: {filepath}")
        return filepath
    
    def post_to_linkedin(self, content: str, image_path: str = None) -> bool:
        """
        Post content to LinkedIn.
        
        Args:
            content: Post content
            image_path: Optional image to attach
            
        Returns:
            True if successful
        """
        if not self.page:
            if not self._setup_browser(headless=True):
                return False
        
        # Check if logged in
        if not self._is_logged_in():
            print("❌ Not logged in to LinkedIn")
            print("   Run: python linkedin_poster.py --login")
            return False
        
        try:
            # Navigate to LinkedIn
            self.page.goto(self.linkedin_url, timeout=30000)
            time.sleep(3)
            
            # Click on "Start a post"
            start_post = self.page.query_selector('[data-testid="update-component-start-a-post"]')
            if not start_post:
                # Try alternative selector
                start_post = self.page.query_selector('button:has-text("Start a post")')
            
            if start_post:
                start_post.click()
                time.sleep(2)
            else:
                print("⚠️  Could not find 'Start a post' button")
                print("   Opening LinkedIn manually...")
                return False
            
            # Find the text input and fill content
            textareas = self.page.query_selector_all('textarea')
            if textareas:
                textareas[0].fill(content)
                time.sleep(1)
            
            # Add image if provided
            if image_path and Path(image_path).exists():
                # Find file input for media
                file_input = self.page.query_selector('input[type="file"]')
                if file_input:
                    file_input.set_input_files(str(image_path))
                    time.sleep(2)
            
            # Click Post button
            post_button = self.page.query_selector('button:has-text("Post")')
            if post_button:
                print("⏳ Posting to LinkedIn...")
                post_button.click()
                time.sleep(3)
                
                # Wait for confirmation
                print("✅ Post submitted successfully!")
                return True
            else:
                print("⚠️  Could not find Post button")
                return False
                
        except Exception as e:
            print(f"❌ Error posting to LinkedIn: {e}")
            return False
    
    def create_approval_request(self, content: str, post_type: str = 'general') -> Path:
        """
        Create an approval request for the post.
        
        Args:
            content: Post content
            post_type: Type of post
            
        Returns:
            Path to approval request file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'LINKEDIN_APPROVAL_{post_type}_{timestamp}.md'
        filepath = self.pending_approval / filename
        
        markdown = f'''---
type: approval_request
action: linkedin_post
post_type: {post_type}
created: {datetime.now().isoformat()}
status: pending
platform: LinkedIn
---

# 🔔 LinkedIn Post Approval Required

## Post Content

{content}

---

## To Approve
1. Review the post content above
2. Move this file to /Approved folder
3. The post will be published automatically

## To Reject
1. Move this file to /Rejected folder
2. Add a comment explaining why

## To Edit
1. Edit the content above
2. Save the file
3. Move to /Approved when ready

---
*Approval request created by AI Employee*
'''
        
        filepath.write_text(markdown)
        
        print(f"✅ Approval request created: {filepath}")
        return filepath
    
    def schedule_post(self, content: str, schedule_time: datetime, 
                     post_type: str = 'general') -> Path:
        """
        Schedule a post for later.
        
        Args:
            content: Post content
            schedule_time: When to post
            post_type: Type of post
            
        Returns:
            Path to scheduled post file
        """
        scheduled_folder = self.vault_path / 'Scheduled_Posts'
        scheduled_folder.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        schedule_str = schedule_time.strftime('%Y%m%d_%H%M%S')
        filename = f'LINKEDIN_SCHEDULED_{post_type}_{schedule_str}.md'
        filepath = scheduled_folder / filename
        
        markdown = f'''---
type: scheduled_post
action: linkedin_post
post_type: {post_type}
created: {datetime.now().isoformat()}
scheduled_for: {schedule_time.isoformat()}
status: scheduled
platform: LinkedIn
---

# 📅 Scheduled LinkedIn Post

## Scheduled For
**{schedule_time.strftime('%B %d, %Y at %I:%M %p')}**

## Post Content

{content}

---

## Notes
- This post is scheduled for automatic publishing
- Move to /Done to cancel
- Edit content before scheduled time if needed

---
*Scheduled by AI Employee*
'''
        
        filepath.write_text(markdown)
        
        print(f"✅ Post scheduled for {schedule_time.strftime('%B %d, %Y at %I:%M %p')}: {filepath}")
        return filepath


def main():
    """Main entry point"""
    if not PLAYWRIGHT_AVAILABLE:
        print("❌ Playwright not installed")
        print("   Install with: pip install playwright")
        print("   Then: playwright install chromium")
        sys.exit(1)
    
    parser = argparse.ArgumentParser(description='LinkedIn Auto-Poster')
    parser.add_argument('vault_path', nargs='?', help='Path to Obsidian vault')
    parser.add_argument('--login', action='store_true', help='Login to LinkedIn')
    parser.add_argument('--draft', action='store_true', help='Create draft post')
    parser.add_argument('--post', action='store_true', help='Post to LinkedIn')
    parser.add_argument('--schedule', help='Schedule post (YYYY-MM-DD HH:MM)')
    parser.add_argument('--type', default='weekly_update', 
                       help='Post type: milestone, announcement, weekly_update, etc.')
    parser.add_argument('--content', help='Custom post content')
    args = parser.parse_args()
    
    if not args.vault_path:
        args.vault_path = str(Path(__file__).parent.parent)
    
    # Create poster
    poster = LinkedInPoster(args.vault_path)
    
    if args.login:
        poster.login(headless=False)
    
    elif args.draft:
        custom_data = {}
        if args.content:
            custom_data['announcement'] = args.content
        
        poster.create_draft_post(args.type, custom_data)
    
    elif args.post:
        if args.content:
            content = args.content
        else:
            content = poster.generate_post_content(args.type)
        
        print("📝 Post content:")
        print("-" * 40)
        print(content)
        print("-" * 40)
        print()
        
        # Create approval request
        poster.create_approval_request(content, args.type)
        print("\n✅ Approval request created in /Pending_Approval")
        print("   Move to /Approved to publish")
    
    elif args.schedule:
        try:
            schedule_time = datetime.strptime(args.schedule, '%Y-%m-%d %H:%M')
            
            if args.content:
                content = args.content
            else:
                content = poster.generate_post_content(args.type)
            
            poster.schedule_post(content, schedule_time, args.type)
            
        except ValueError as e:
            print(f"❌ Invalid date format. Use: YYYY-MM-DD HH:MM")
            sys.exit(1)
    
    else:
        parser.print_help()
        print("\nExamples:")
        print("  python linkedin_poster.py /vault --login")
        print("  python linkedin_poster.py /vault --draft --type weekly_update")
        print("  python linkedin_poster.py /vault --post --type milestone")
        print("  python linkedin_poster.py /vault --schedule '2026-03-10 09:00'")


if __name__ == '__main__':
    main()
