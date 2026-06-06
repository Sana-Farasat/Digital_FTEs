#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Automation - Posts content and engages on LinkedIn.

Uses Playwright for browser automation to:
- Post content to LinkedIn
- Engage with network (like, comment)
- Send connection requests
- Search for leads

Prerequisites:
1. LinkedIn account
2. Playwright installed (pip install playwright)
3. Playwright browsers installed (playwright install)
4. Active LinkedIn session (will be saved)

Usage:
    python linkedin_automation.py post --content "Your post content" --hashtags "AI,Automation"
    python linkedin_automation.py engage --likes 5 --comments 2
    python linkedin_automation.py connect --profile "https://linkedin.com/in/username" --message "Hi..."
    python linkedin_automation.py search --query "AI consultants" --type "people"

Environment Variables:
    LINKEDIN_SESSION_PATH: Path to save browser session (default: ./linkedin_session)
    DRY_RUN: If 'true', log only, don't execute actions (default: false)
    MAX_CONNECTIONS_PER_DAY: Max connection requests per day (default: 20)

⚠️ WARNING: Be aware of LinkedIn's Terms of Service.
This script is for personal use only. Excessive automation may violate ToS.
"""

import os
import sys
import time
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict

# Try to import Playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logging.warning("Playwright not installed. Run: pip install playwright && playwright install")


@dataclass
class LinkedInPost:
    """Represents a LinkedIn post."""
    content: str
    hashtags: List[str]
    status: str = 'draft'
    scheduled_time: Optional[str] = None
    posted_time: Optional[str] = None
    post_url: Optional[str] = None


@dataclass
class LinkedInProfile:
    """Represents a LinkedIn profile."""
    name: str
    headline: str
    profile_url: str
    company: Optional[str] = None
    location: Optional[str] = None
    connections: Optional[str] = None


class LinkedInAutomation:
    """Automates LinkedIn activities."""

    LINKEDIN_URL = "https://www.linkedin.com"
    LINKEDIN_FEED = "https://www.linkedin.com/feed"
    LINKEDIN_NETWORK = "https://www.linkedin.com/mynetwork"

    # Daily limits to stay within LinkedIn's guidelines
    DEFAULT_LIMITS = {
        'posts': 2,
        'likes': 50,
        'comments': 20,
        'connections': 20,
        'messages': 50
    }

    def __init__(self, session_path: str, dry_run: bool = False):
        """
        Initialize LinkedIn Automation.

        Args:
            session_path: Path to save browser session data
            dry_run: If True, log only without executing
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright not installed")

        self.session_path = Path(session_path)
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.dry_run = dry_run

        self.logger = logging.getLogger(__name__)
        self.limits = self.DEFAULT_LIMITS.copy()

        # Load daily activity tracking
        self.activity_log = self._load_activity_log()

        self.logger.info(f"Session path: {self.session_path}")
        self.logger.info(f"Dry run: {dry_run}")

    def _load_activity_log(self) -> Dict:
        """Load today's activity log to track limits."""
        log_file = self.session_path / 'activity_log.json'
        today = datetime.now().strftime('%Y-%m-%d')

        if log_file.exists():
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Reset if it's a new day
                    if data.get('date') != today:
                        return {'date': today, 'posts': 0, 'likes': 0, 'comments': 0, 'connections': 0}
                    return data
            except:
                pass

        return {'date': today, 'posts': 0, 'likes': 0, 'comments': 0, 'connections': 0}

    def _save_activity_log(self):
        """Save activity log."""
        log_file = self.session_path / 'activity_log.json'
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(self.activity_log, f, indent=2)

    def _check_limit(self, action: str) -> bool:
        """
        Check if action is within daily limits.

        Args:
            action: Type of action (posts, likes, comments, connections)

        Returns:
            True if within limit
        """
        current = self.activity_log.get(action, 0)
        limit = self.limits.get(action, 100)
        return current < limit

    def _increment_activity(self, action: str):
        """Increment activity counter."""
        self.activity_log[action] = self.activity_log.get(action, 0) + 1
        self._save_activity_log()

    def post_content(self, content: str, hashtags: List[str] = None) -> Dict:
        """
        Post content to LinkedIn.

        Args:
            content: Post text content
            hashtags: List of hashtags

        Returns:
            Result dictionary with success status and post URL
        """
        if not self._check_limit('posts'):
            self.logger.warning("Daily post limit reached")
            return {'success': False, 'error': 'Daily post limit reached'}

        if self.dry_run:
            self.logger.info(f"[DRY RUN] Would post: {content[:100]}...")
            self._increment_activity('posts')
            return {'success': True, 'dry_run': True}

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-dev-shm-usage'
                    ]
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                self.logger.info("Navigating to LinkedIn feed...")
                page.goto(self.LINKEDIN_FEED, timeout=60000)

                try:
                    # Wait for feed to load
                    page.wait_for_selector('[aria-label="Start a post"]', timeout=30000)
                    self.logger.info("LinkedIn feed loaded")

                    # Click "Start a post"
                    page.click('[aria-label="Start a post"]')
                    time.sleep(2)

                    # Wait for dialog and find text area
                    page.wait_for_selector('[role="dialog"]')
                    time.sleep(1)

                    # Find the text area and type content
                    # LinkedIn's structure changes, so we use multiple selectors
                    text_selectors = [
                        '[role="dialog"] div[contenteditable="true"]',
                        '[role="dialog"] textarea',
                        '[role="dialog"] [aria-label*="post"]'
                    ]

                    text_entered = False
                    for selector in text_selectors:
                        try:
                            text_area = page.query_selector(selector)
                            if text_area:
                                text_area.click()
                                time.sleep(0.5)
                                # Type content character by character for reliability
                                for char in content:
                                    page.keyboard.type(char, delay=50)
                                text_entered = True
                                self.logger.info("Content entered successfully")
                                break
                        except Exception as e:
                            self.logger.debug(f"Selector failed: {selector} - {e}")
                            continue

                    if not text_entered:
                        # Fallback: Use evaluate to set text
                        page.evaluate(f'''
                            () => {{
                                const textArea = document.querySelector('[role="dialog"] div[contenteditable="true"]');
                                if (textArea) {{
                                    textArea.innerText = `{content}`;
                                }}
                            }}
                        ''')
                        self.logger.info("Content entered via evaluate")

                    # Add hashtags if provided
                    if hashtags:
                        hashtag_text = ' '.join([f'#{tag}' for tag in hashtags])
                        page.keyboard.type('\n\n' + hashtag_text, delay=50)

                    time.sleep(2)

                    # Take screenshot before posting (for audit)
                    screenshot_path = self.session_path / f'post_preview_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    page.screenshot(path=str(screenshot_path))
                    self.logger.info(f"Preview screenshot: {screenshot_path}")

                    # Click "Post" button
                    post_button_selectors = [
                        'button:has-text("Post")',
                        'button:has-text("Share")'
                    ]

                    for selector in post_button_selectors:
                        try:
                            if page.is_visible(selector):
                                page.click(selector)
                                self.logger.info("Post button clicked")
                                break
                        except:
                            continue

                    # Wait for confirmation
                    time.sleep(3)

                    # Check if post was successful
                    success_indicators = [
                        page.is_visible('.share-update-feed-container'),
                        page.is_visible('text="Your post has been shared"'),
                        page.is_visible('text="Posted"')
                    ]

                    if any(success_indicators):
                        self.logger.info("Post successful!")
                        self._increment_activity('posts')

                        # Get post URL
                        current_url = page.url
                        self._save_activity_log()

                        return {
                            'success': True,
                            'post_url': current_url,
                            'timestamp': datetime.now().isoformat(),
                            'screenshot': str(screenshot_path)
                        }
                    else:
                        self.logger.warning("Post may not have been successful")
                        return {'success': False, 'error': 'Post confirmation not detected'}

                except PlaywrightTimeout as e:
                    self.logger.error(f"Timeout: {e}")
                    return {'success': False, 'error': 'Timeout waiting for LinkedIn'}
                except Exception as e:
                    self.logger.error(f"Error posting: {e}")
                    # Save error screenshot
                    error_path = self.session_path / f'post_error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    page.screenshot(path=str(error_path))
                    return {'success': False, 'error': str(e)}
                finally:
                    browser.close()

        except Exception as e:
            self.logger.error(f"Playwright error: {e}")
            return {'success': False, 'error': str(e)}

    def engage_with_feed(self, likes: int = 5, comments: int = 2) -> Dict:
        """
        Engage with posts in LinkedIn feed.

        Args:
            likes: Number of posts to like
            comments: Number of posts to comment on

        Returns:
            Result dictionary with engagement stats
        """
        results = {'likes': 0, 'comments': 0, 'errors': []}

        if self.dry_run:
            self.logger.info(f"[DRY RUN] Would like {likes} posts and comment on {comments} posts")
            return results

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                page.goto(self.LINKEDIN_FEED, timeout=60000)
                page.wait_for_selector('ul.mn-news-feed', timeout=30000)

                # Get all posts
                posts = page.query_selector_all('ul.mn-news-feed li')
                self.logger.info(f"Found {len(posts)} posts in feed")

                # Like posts
                for i, post in enumerate(posts[:likes * 2]):  # Check more posts than needed
                    if results['likes'] >= likes:
                        break

                    try:
                        # Find like button
                        like_button = post.query_selector('button[aria-label*="Like"]')
                        if like_button:
                            like_button.click()
                            time.sleep(1)
                            results['likes'] += 1
                            self._increment_activity('likes')
                            self.logger.info(f"Liked post {results['likes']}")
                    except Exception as e:
                        results['errors'].append(f"Like error: {e}")
                        continue

                # Comment on posts
                comment_texts = [
                    "Great insights! Thanks for sharing.",
                    "This is really valuable information.",
                    "Thanks for posting this!",
                    "Well said! 👏",
                    "Interesting perspective!"
                ]

                for i, post in enumerate(posts):
                    if results['comments'] >= comments:
                        break

                    try:
                        # Find comment button
                        comment_button = post.query_selector('button[aria-label*="Comment"]')
                        if comment_button:
                            comment_button.click()
                            time.sleep(1)

                            # Find comment input and type
                            comment_input = page.query_selector('[aria-label*="comment"]')
                            if comment_input:
                                comment_input.click()
                                time.sleep(0.5)
                                page.keyboard.type(comment_texts[i % len(comment_texts)], delay=50)
                                time.sleep(1)

                                # Submit comment
                                submit_button = page.query_selector('button:has-text("Comment")')
                                if submit_button:
                                    submit_button.click()
                                    time.sleep(2)
                                    results['comments'] += 1
                                    self._increment_activity('comments')
                                    self.logger.info(f"Commented on post {results['comments']}")
                    except Exception as e:
                        results['errors'].append(f"Comment error: {e}")
                        continue

                browser.close()

        except Exception as e:
            self.logger.error(f"Engagement error: {e}")
            results['errors'].append(str(e))

        self._save_activity_log()
        return results

    def send_connection_request(self, profile_url: str, message: str) -> Dict:
        """
        Send a connection request with personalized message.

        Args:
            profile_url: URL of the profile to connect with
            message: Personalized connection message

        Returns:
            Result dictionary
        """
        if not self._check_limit('connections'):
            self.logger.warning("Daily connection limit reached")
            return {'success': False, 'error': 'Daily connection limit reached'}

        if self.dry_run:
            self.logger.info(f"[DRY RUN] Would send connection request to {profile_url}")
            self._increment_activity('connections')
            return {'success': True, 'dry_run': True}

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                page.goto(profile_url, timeout=60000)
                time.sleep(3)

                try:
                    # Find and click Connect button
                    connect_button = page.query_selector('button:has-text("Connect")')
                    if not connect_button:
                        # Already connected
                        return {'success': False, 'error': 'Already connected or button not found'}

                    connect_button.click()
                    time.sleep(2)

                    # Check for "Add a note" option
                    add_note_button = page.query_selector('button:has-text("Add a note")')
                    if add_note_button:
                        add_note_button.click()
                        time.sleep(1)

                        # Find message textarea and type personalized message
                        message_area = page.query_selector('textarea')
                        if message_area:
                            message_area.click()
                            time.sleep(0.5)
                            for char in message:
                                page.keyboard.type(char, delay=50)
                            time.sleep(1)

                        # Click Send
                        send_button = page.query_selector('button:has-text("Send")')
                        if send_button:
                            send_button.click()
                            time.sleep(2)
                        else:
                            return {'success': False, 'error': 'Send button not found'}
                    else:
                        # Send without note
                        send_button = page.query_selector('button:has-text("Send")')
                        if send_button:
                            send_button.click()
                            time.sleep(2)

                    self.logger.info("Connection request sent!")
                    self._increment_activity('connections')
                    self._save_activity_log()

                    return {
                        'success': True,
                        'profile_url': profile_url,
                        'timestamp': datetime.now().isoformat()
                    }

                except Exception as e:
                    self.logger.error(f"Connection error: {e}")
                    return {'success': False, 'error': str(e)}
                finally:
                    browser.close()

        except Exception as e:
            self.logger.error(f"Playwright error: {e}")
            return {'success': False, 'error': str(e)}

    def search_profiles(self, query: str, search_type: str = 'people') -> List[LinkedInProfile]:
        """
        Search for LinkedIn profiles.

        Args:
            query: Search query
            search_type: Type of search (people, companies, jobs)

        Returns:
            List of LinkedInProfile objects
        """
        profiles = []

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                # Navigate to search
                search_url = f"{self.LINKEDIN_URL}/search/results/{search_type}/?keywords={query.replace(' ', '%20')}"
                page.goto(search_url, timeout=60000)
                time.sleep(3)

                try:
                    # Wait for results
                    page.wait_for_selector('.search-results-container', timeout=30000)

                    # Extract profile data
                    profiles_data = page.evaluate('''
                        () => {
                            const results = [];
                            const items = document.querySelectorAll('.search-results-container li');
                            
                            items.forEach(item => {
                                const link = item.querySelector('a[href*="/in/"]');
                                const name = item.querySelector('h3')?.textContent || '';
                                const headline = item.querySelector('.t-14')?.textContent || 
                                                 item.querySelector('[dir="auto"]')?.textContent || '';
                                
                                if (link && name) {
                                    results.push({
                                        name: name.trim(),
                                        headline: headline.trim(),
                                        profile_url: link.href.split('?')[0]
                                    });
                                }
                            });
                            
                            return results;
                        }
                    ''')

                    for data in profiles_data[:20]:  # Limit to 20 profiles
                        profiles.append(LinkedInProfile(**data))

                    self.logger.info(f"Found {len(profiles)} profiles")

                except PlaywrightTimeout:
                    self.logger.warning("Search results not loaded")

                browser.close()

        except Exception as e:
            self.logger.error(f"Search error: {e}")

        return profiles


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='LinkedIn Automation Tool')
    parser.add_argument('action', choices=['post', 'engage', 'connect', 'search'],
                        help='Action to perform')
    parser.add_argument('--content', type=str, help='Post content')
    parser.add_argument('--hashtags', type=str, help='Comma-separated hashtags')
    parser.add_argument('--likes', type=int, default=5, help='Number of likes')
    parser.add_argument('--comments', type=int, default=2, help='Number of comments')
    parser.add_argument('--profile', type=str, help='Profile URL for connection')
    parser.add_argument('--message', type=str, help='Connection message')
    parser.add_argument('--query', type=str, help='Search query')
    parser.add_argument('--type', type=str, default='people', help='Search type')
    parser.add_argument('--session-path', type=str, default='./linkedin_session',
                        help='Session storage path')
    parser.add_argument('--dry-run', action='store_true', help='Dry run mode')

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create automation instance
    automation = LinkedInAutomation(
        session_path=args.session_path,
        dry_run=args.dry_run
    )

    # Execute action
    if args.action == 'post':
        if not args.content:
            logging.error("Content required for post action")
            sys.exit(1)
        hashtags = args.hashtags.split(',') if args.hashtags else []
        result = automation.post_content(args.content, hashtags)
        print(f"Post result: {result}")

    elif args.action == 'engage':
        result = automation.engage_with_feed(args.likes, args.comments)
        print(f"Engagement result: {result}")

    elif args.action == 'connect':
        if not args.profile or not args.message:
            logging.error("Profile URL and message required for connect action")
            sys.exit(1)
        result = automation.send_connection_request(args.profile, args.message)
        print(f"Connection result: {result}")

    elif args.action == 'search':
        if not args.query:
            logging.error("Query required for search action")
            sys.exit(1)
        profiles = automation.search_profiles(args.query, args.type)
        print(f"Found {len(profiles)} profiles:")
        for p in profiles:
            print(f"  - {p.name}: {p.headline}")


if __name__ == "__main__":
    main()
