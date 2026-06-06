#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Watcher - Monitors Gmail for new important/unread messages.

Creates action files in Needs_Action folder for Claude Code to process.

Prerequisites:
1. Enable Gmail API in Google Cloud Console
2. Create OAuth 2.0 credentials
3. Download credentials.json to scripts/ folder
4. Run once interactively to authorize

Usage:
    python gmail_watcher.py

Environment Variables:
    GMAIL_CREDENTIALS_PATH: Path to credentials.json (default: ./credentials.json)
    VAULT_PATH: Path to Obsidian vault (default: ../AI_Employee_Vault)
    CHECK_INTERVAL: Seconds between checks (default: 120)
    DRY_RUN: If 'true', log only, don't create files (default: false)
"""

import os
import sys
import base64
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from email import message_from_bytes

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from base_watcher import BaseWatcher
import logging

logger = logging.getLogger(__name__)

# Try to import Google API libraries
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from google.auth.transport.requests import Request
    from google.oauth2 import reauth
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    logger.warning("Google API libraries not installed. Run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")


class GmailWatcher(BaseWatcher):
    """Watches Gmail for new important/unread messages."""
    
    # If modifying scopes, delete token.json
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, vault_path: str, credentials_path: str, check_interval: int = 120):
        """
        Initialize Gmail Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            credentials_path: Path to Gmail OAuth credentials.json
            check_interval: Seconds between checks (default: 120)
        """
        if not GOOGLE_AVAILABLE:
            raise ImportError("Google API libraries not installed")
        
        super().__init__(vault_path, check_interval)
        
        self.credentials_path = Path(credentials_path)
        self.token_path = self.credentials_path.parent / 'token.json'
        self.service = None
        self.dry_run = os.getenv('DRY_RUN', 'false').lower() == 'true'
        
        # Keywords that indicate urgency
        self.urgent_keywords = [
            'urgent', 'asap', 'emergency', 'important', 'priority',
            'invoice', 'payment', 'deadline', 'review', 'approval'
        ]
        
        self._authenticate()
    
    def _authenticate(self) -> bool:
        """
        Authenticate with Gmail API.
        
        Returns:
            True if authentication successful
        """
        try:
            creds = None
            
            # Load token from previous run
            if self.token_path.exists():
                creds = Credentials.from_authorized_user_file(
                    self.token_path, self.SCOPES
                )
            
            # Refresh or get new credentials
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not self.credentials_path.exists():
                        self.logger.error(
                            f"Credentials file not found: {self.credentials_path}\n"
                            "Please download credentials.json from Google Cloud Console"
                        )
                        return False
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, self.SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                
                # Save credentials for next run
                with open(self.token_path, 'w', encoding='utf-8') as token:
                    token.write(creds.to_json())
            
            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info("Successfully authenticated with Gmail API")
            return True
            
        except Exception as e:
            self.logger.error(f"Authentication failed: {e}")
            return False
    
    def check_for_updates(self) -> List[Dict]:
        """
        Check for new unread/important Gmail messages.
        
        Returns:
            List of message dictionaries
        """
        if not self.service:
            self.logger.warning("Gmail service not initialized")
            return []
        
        try:
            # Search for unread messages, optionally filter by importance
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()
            
            messages = results.get('messages', [])
            new_messages = []
            
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    # Fetch full message
                    full_msg = self.service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='full'
                    ).execute()
                    
                    message_data = self._parse_message(full_msg)
                    
                    # Check if urgent
                    message_data['is_urgent'] = self._check_urgency(message_data)
                    
                    new_messages.append(message_data)
                    self.processed_ids.add(msg['id'])
            
            return new_messages
            
        except HttpError as error:
            self.logger.error(f"Gmail API error: {error}")
            if error.resp.status == 401:
                self.logger.info("Attempting to re-authenticate...")
                self._authenticate()
            return []
        except Exception as e:
            self.logger.error(f"Error checking Gmail: {e}")
            return []
    
    def _parse_message(self, full_msg: Dict) -> Dict:
        """
        Parse Gmail message into structured format.
        
        Args:
            full_msg: Full Gmail message object
            
        Returns:
            Parsed message dictionary
        """
        headers = {h['name']: h['value'] for h in full_msg['payload']['headers']}
        
        # Get body
        body = ''
        if 'parts' in full_msg['payload']:
            for part in full_msg['payload']['parts']:
                if part['mimeType'] == 'text/plain' and 'data' in part['body']:
                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
                    break
        elif 'body' in full_msg['payload']:
            data = full_msg['payload']['body'].get('data', '')
            if data:
                body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        
        # Get attachments info
        attachments = []
        if 'parts' in full_msg['payload']:
            for part in full_msg['payload']['parts']:
                if part['filename'] and part['body'].get('attachmentId'):
                    attachments.append({
                        'filename': part['filename'],
                        'attachmentId': part['body']['attachmentId']
                    })
        
        return {
            'id': full_msg['id'],
            'threadId': full_msg.get('threadId'),
            'from': headers.get('From', 'Unknown'),
            'to': headers.get('To', ''),
            'subject': headers.get('Subject', 'No Subject'),
            'date': headers.get('Date', ''),
            'snippet': full_msg.get('snippet', ''),
            'body': body,
            'attachments': attachments,
            'labels': full_msg.get('labelIds', [])
        }
    
    def _check_urgency(self, message: Dict) -> bool:
        """
        Check if message is urgent based on keywords.
        
        Args:
            message: Parsed message dictionary
            
        Returns:
            True if urgent
        """
        text_to_check = f"{message['subject']} {message['snippet']} {message['body']}".lower()
        return any(keyword in text_to_check for keyword in self.urgent_keywords)
    
    def create_action_file(self, item: Dict) -> Optional[Path]:
        """
        Create action file in Needs_Action folder.
        
        Args:
            item: Message dictionary
            
        Returns:
            Path to created file
        """
        if self.dry_run:
            self.logger.info(f"[DRY RUN] Would create action file for: {item['subject']}")
            return None
        
        try:
            # Generate filename
            safe_subject = self.sanitize_filename(item['subject'][:50])
            msg_id = item['id'][:8]
            filename = f"EMAIL_{msg_id}_{safe_subject}.md"
            filepath = self.needs_action / filename
            
            # Determine priority
            priority = 'high' if item['is_urgent'] else 'normal'
            
            # Generate frontmatter
            frontmatter = self.generate_frontmatter(
                item_type='email',
                message_id=item['id'],
                thread_id=item['threadId'],
                sender=f'"{item["from"]}"',
                subject=f'"{item["subject"]}"',
                priority=priority,
                has_attachments=str(len(item['attachments']) > 0).lower()
            )
            
            # Generate content
            content = f"""{frontmatter}

## Email Content

**From:** {item['from']}  
**To:** {item['to']}  
**Date:** {item['date']}  
**Subject:** {item['subject']}

---

{item['body'] if item['body'] else item['snippet']}

---

## Attachments

{self._format_attachments(item['attachments'])}

## Suggested Actions

- [ ] Read full email
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
{"- [ ] Download attachments" if item['attachments'] else ""}

## Notes

*Add notes here...*

---
*Created by Gmail Watcher at {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""
            
            filepath.write_text(content, encoding='utf-8')
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return None
    
    def _format_attachments(self, attachments: List[Dict]) -> str:
        """Format attachments list for markdown."""
        if not attachments:
            return "*No attachments*"
        
        lines = ["| Filename | Action |", "|----------|--------|"]
        for att in attachments:
            lines.append(f"| {att['filename']} | [Download via Gmail] |")
        return "\n".join(lines)
    
    def mark_as_read(self, message_id: str) -> bool:
        """
        Mark a message as read.
        
        Args:
            message_id: Gmail message ID
            
        Returns:
            True if successful
        """
        if self.dry_run:
            self.logger.info(f"[DRY RUN] Would mark {message_id} as read")
            return True
        
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            self.logger.info(f"Marked message {message_id} as read")
            return True
        except Exception as e:
            self.logger.error(f"Error marking message as read: {e}")
            return False


def main():
    """Main entry point."""
    # Get configuration from environment
    vault_path = os.getenv('VAULT_PATH', '../AI_Employee_Vault')
    credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', './credentials.json')
    check_interval = int(os.getenv('CHECK_INTERVAL', '120'))

    # Convert to absolute paths
    vault_path = Path(vault_path).resolve()
    
    # Fix credentials path - check both current dir and scripts/
    credentials_path = Path(credentials_path).resolve()
    if not credentials_path.exists():
        # Try scripts/credentials.json
        alt_credentials = Path(__file__).parent / 'credentials.json'
        if alt_credentials.exists():
            credentials_path = alt_credentials
            logger.info(f"Using credentials from: {credentials_path}")
    
    # Validate paths
    if not vault_path.exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    if not credentials_path.exists():
        logger.error(f"Credentials file not found: {credentials_path}")
        logger.info("Please download credentials.json from Google Cloud Console")
        sys.exit(1)
    
    logger.info(f"Vault: {vault_path}")
    logger.info(f"Credentials: {credentials_path}")
    logger.info(f"Check interval: {check_interval}s")
    
    if os.getenv('DRY_RUN', 'false').lower() == 'true':
        logger.info("DRY RUN MODE - No files will be created")
    
    # Create and run watcher
    try:
        watcher = GmailWatcher(
            vault_path=str(vault_path),
            credentials_path=str(credentials_path),
            check_interval=check_interval
        )
        watcher.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
