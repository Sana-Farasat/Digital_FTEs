#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WhatsApp Watcher - Monitors WhatsApp Web for new important messages.

Creates action files in Needs_Action folder for Claude Code to process.
Uses Playwright for browser automation.

Prerequisites:
1. WhatsApp Web account
2. Playwright installed (pip install playwright)
3. Playwright browsers installed (playwright install)
4. Session will be saved for persistent login

Usage:
    python whatsapp_watcher.py

Environment Variables:
    VAULT_PATH: Path to Obsidian vault (default: ../AI_Employee_Vault)
    WHATSAPP_SESSION_PATH: Path to save browser session (default: ./whatsapp_session)
    CHECK_INTERVAL: Seconds between checks (default: 60)
    DRY_RUN: If 'true', log only, don't create files (default: false)

⚠️ WARNING: Be aware of WhatsApp's Terms of Service.
This script is for personal use only. Commercial automation may violate ToS.
"""

import os
import sys
import time
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from base_watcher import BaseWatcher

# Try to import Playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logging.warning("Playwright not installed. Run: pip install playwright && playwright install")


@dataclass
class WhatsAppMessage:
    """Represents a WhatsApp message."""
    id: str
    contact: str
    message: str
    timestamp: str
    is_group: bool
    group_name: Optional[str] = None
    is_urgent: bool = False
    has_media: bool = False


class WhatsAppWatcher(BaseWatcher):
    """Watches WhatsApp Web for new important messages."""

    # WhatsApp Web URL
    WHATSAPP_WEB_URL = "https://web.whatsapp.com"

    # Keywords that indicate urgency
    URGENT_KEYWORDS = [
        'urgent', 'asap', 'emergency', 'important', 'priority',
        'invoice', 'payment', 'deadline', 'review', 'approval',
        'help', 'asap', 'call me', 'call back'
    ]

    def __init__(self, vault_path: str, session_path: str, check_interval: int = 60):
        """
        Initialize WhatsApp Watcher.

        Args:
            vault_path: Path to Obsidian vault
            session_path: Path to save browser session data
            check_interval: Seconds between checks (default: 60)
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright not installed")

        super().__init__(vault_path, check_interval)

        self.session_path = Path(session_path)
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.dry_run = os.getenv('DRY_RUN', 'false').lower() == 'true'

        # Track last message per chat to detect new ones
        self.last_messages = {}

        self.logger.info(f"Session path: {self.session_path}")

    def check_for_updates(self) -> List[WhatsAppMessage]:
        """
        Check for new WhatsApp messages.

        Returns:
            List of new WhatsAppMessage objects
        """
        new_messages = []

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-dev-shm-usage'
                    ]
                )

                # Get or create page
                if len(browser.pages) > 0:
                    page = browser.pages[0]
                else:
                    page = browser.new_page()

                self.logger.info("Navigating to WhatsApp Web...")

                try:
                    # Navigate to WhatsApp Web
                    page.goto(self.WHATSAPP_WEB_URL, timeout=60000)

                    # Wait for chat list to load (indicates logged in)
                    try:
                        page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                        self.logger.info("Successfully loaded WhatsApp Web")
                    except PlaywrightTimeout:
                        self.logger.warning("WhatsApp Web not loaded - may need QR scan")
                        # Save screenshot for debugging
                        page.screenshot(path='whatsapp_login.png')
                        self.logger.info("Screenshot saved: whatsapp_login.png")
                        browser.close()
                        return []

                    # Wait a moment for messages to load
                    time.sleep(3)

                    # Get all chats with unread messages
                    unread_chats = self._get_unread_chats(page)
                    self.logger.info(f"Found {len(unread_chats)} chats with unread messages")

                    for chat_data in unread_chats:
                        messages = self._get_chat_messages(page, chat_data)
                        for msg in messages:
                            if msg.id not in self.processed_ids:
                                # Check urgency
                                msg.is_urgent = self._check_urgency(msg.message)
                                new_messages.append(msg)
                                self.processed_ids.add(msg.id)

                    # Mark messages as read (optional - comment out if you want to keep them unread)
                    # self._mark_as_read(page, unread_chats)

                except Exception as e:
                    self.logger.error(f"Error during WhatsApp check: {e}")
                    # Save screenshot for debugging
                    try:
                        page.screenshot(path='whatsapp_error.png')
                        self.logger.info("Error screenshot saved: whatsapp_error.png")
                    except:
                        pass

                finally:
                    browser.close()

        except Exception as e:
            self.logger.error(f"Playwright error: {e}")

        return new_messages

    def _get_unread_chats(self, page) -> List[Dict]:
        """
        Get list of chats with unread messages.

        Args:
            page: Playwright page object

        Returns:
            List of chat info dictionaries
        """
        chats = []

        try:
            # Find all chat items with unread indicator
            # WhatsApp Web structure may change, these selectors are current as of 2024
            unread_selectors = [
                '[aria-label*="unread"]',  # Chats with unread messages
                '[data-testid="chat-list"] [aria-level="2"]'  # All chats in list
            ]

            chat_elements = []
            for selector in unread_selectors:
                try:
                    elements = page.query_selector_all(selector)
                    if elements:
                        chat_elements = elements
                        break
                except:
                    continue

            for chat in chat_elements[:20]:  # Limit to 20 chats
                try:
                    chat_data = page.evaluate('''
                        (element) => {
                            return {
                                name: element.getAttribute('aria-label') || 
                                      element.querySelector('[dir="auto"]')?.textContent || 'Unknown',
                                hasUnread: element.getAttribute('aria-label')?.includes('unread') || false
                            };
                        }
                    ''', chat)

                    if chat_data['name'] and chat_data['name'] != 'Unknown':
                        chats.append(chat_data)
                except Exception as e:
                    self.logger.debug(f"Error extracting chat data: {e}")
                    continue

        except Exception as e:
            self.logger.error(f"Error getting unread chats: {e}")

        return chats

    def _get_chat_messages(self, page, chat_data: Dict) -> List[WhatsAppMessage]:
        """
        Get messages from a specific chat.

        Args:
            page: Playwright page object
            chat_data: Chat information

        Returns:
            List of WhatsAppMessage objects
        """
        messages = []

        try:
            # Click on chat to open it
            chat_name = chat_data.get('name', '')
            
            # Find and click the chat
            chat_selector = f'[aria-label*="{chat_name[:20]}"]'
            try:
                chat_element = page.query_selector(chat_selector)
                if chat_element:
                    chat_element.click()
                    time.sleep(1)  # Wait for chat to load
            except:
                pass

            # Get messages from the chat
            message_elements = page.query_selector_all('[data-testid="chat-message"]')

            for msg_elem in message_elements[-10:]:  # Get last 10 messages
                try:
                    msg_data = page.evaluate('''
                        (element) => {
                            return {
                                text: element.textContent || '',
                                sender: element.getAttribute('data-sender') || 'me',
                                timestamp: element.querySelector('span')?.textContent || ''
                            };
                        }
                    ''', msg_elem)

                    if msg_data['text']:
                        msg_id = f"whatsapp_{chat_name}_{msg_data['timestamp']}_{hash(msg_data['text'])}"
                        messages.append(WhatsAppMessage(
                            id=msg_id,
                            contact=chat_name,
                            message=msg_data['text'],
                            timestamp=msg_data['timestamp'],
                            is_group=False,  # Would need additional logic to detect groups
                            has_media=False  # Would need additional logic to detect media
                        ))
                except Exception as e:
                    self.logger.debug(f"Error extracting message: {e}")
                    continue

        except Exception as e:
            self.logger.error(f"Error getting chat messages: {e}")

        return messages

    def _check_urgency(self, message: str) -> bool:
        """
        Check if message is urgent based on keywords.

        Args:
            message: Message text

        Returns:
            True if urgent
        """
        text_lower = message.lower()
        return any(keyword in text_lower for keyword in self.URGENT_KEYWORDS)

    def _mark_as_read(self, page, chats: List[Dict]):
        """
        Mark chats as read (optional).

        Args:
            page: Playwright page object
            chats: List of chats to mark as read
        """
        if self.dry_run:
            self.logger.info("[DRY RUN] Would mark chats as read")
            return

        try:
            # WhatsApp automatically marks as read when you open the chat
            # This is handled by clicking on chats in _get_chat_messages
            pass
        except Exception as e:
            self.logger.error(f"Error marking as read: {e}")

    def create_action_file(self, item: WhatsAppMessage) -> Optional[Path]:
        """
        Create action file in Needs_Action folder.

        Args:
            item: WhatsAppMessage object

        Returns:
            Path to created file
        """
        if self.dry_run:
            self.logger.info(f"[DRY RUN] Would create action file for: {item.contact}")
            return None

        try:
            # Generate filename
            safe_contact = self.sanitize_filename(item.contact[:30])
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"WHATSAPP_{safe_contact}_{timestamp}.md"
            filepath = self.needs_action / filename

            # Determine priority
            priority = 'high' if item.is_urgent else 'normal'

            # Generate frontmatter
            frontmatter = self.generate_frontmatter(
                item_type='whatsapp',
                message_id=f'"{item.id}"',
                contact=f'"{item.contact}"',
                priority=priority,
                is_group=str(item.is_group).lower(),
                timestamp=f'"{item.timestamp}"'
            )

            # Generate content
            content = f"""{frontmatter}

## WhatsApp Message

**From:** {item.contact}
**Received:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Original Timestamp:** {item.timestamp}
**Priority:** {priority.upper()}

---

### Message Content

{item.message}

---

## Suggested Actions

- [ ] Read message
- [ ] Reply via WhatsApp
- [ ] Forward to relevant party
- [ ] Archive after processing

## Response Draft

*Draft your response here...*

## Notes

*Add notes here...*

---
*Created by WhatsApp Watcher at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
{"**⚠️ URGENT MESSAGE** - Priority response required!" if item.is_urgent else ""}
"""

            filepath.write_text(content, encoding='utf-8')
            self.logger.info(f"Created action file: {filepath.name}")
            return filepath

        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return None


def main():
    """Main entry point."""
    # Get configuration from environment
    vault_path = os.getenv('VAULT_PATH', '././AI_Employee_Vault')
    session_path = os.getenv('WHATSAPP_SESSION_PATH', './whatsapp_session')
    check_interval = int(os.getenv('CHECK_INTERVAL', '60'))

    # Convert to absolute paths
    vault_path = Path(vault_path).resolve()
    session_path = Path(session_path).resolve()

    # Validate paths
    if not vault_path.exists():
        logging.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)

    logging.info(f"Vault: {vault_path}")
    logging.info(f"Session path: {session_path}")
    logging.info(f"Check interval: {check_interval}s")

    if os.getenv('DRY_RUN', 'false').lower() == 'true':
        logging.info("DRY RUN MODE - No files will be created")

    # Create and run watcher
    try:
        watcher = WhatsAppWatcher(
            vault_path=str(vault_path),
            session_path=str(session_path),
            check_interval=check_interval
        )
        watcher.run()
    except KeyboardInterrupt:
        logging.info("Shutting down...")
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
