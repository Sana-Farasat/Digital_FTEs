#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Auto-Poster - Safe, scheduled LinkedIn posting.

This script runs continuously and checks for scheduled LinkedIn posts.
When it's time to post, it executes the LinkedIn automation script.

SAFETY FEATURES:
- Dry-run mode enabled by default
- Requires approval before posting
- Daily limits enforced
- Logs all actions
- Human can stop by moving files

Usage:
    python scripts/auto_linkedin.py

Environment Variables:
    VAULT_PATH: Path to Obsidian vault (default: ./AI_Employee_Vault)
    LINKEDIN_SESSION_PATH: Session storage (default: ./linkedin_session)
    DRY_RUN: If 'true', log only, don't post (default: true)
    CHECK_INTERVAL: Seconds between checks (default: 60)
"""

import os
import sys
import json
import subprocess
import logging
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('auto_linkedin.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


class LinkedInAutoPoster:
    """Safe, scheduled LinkedIn auto-poster."""

    def __init__(self, vault_path: str, session_path: str, check_interval: int = 60):
        """
        Initialize auto-poster.

        Args:
            vault_path: Path to Obsidian vault
            session_path: Path to LinkedIn session storage
            check_interval: Seconds between checks
        """
        self.vault_path = Path(vault_path).resolve()
        self.session_path = Path(session_path)
        self.check_interval = check_interval

        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.content_folder = self.vault_path / 'Content'

        # Ensure folders exist
        for folder in [self.content_folder, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)

        # Session path
        self.session_path.mkdir(parents=True, exist_ok=True)

        # Configuration
        self.dry_run = os.getenv('DRY_RUN', 'true').lower() == 'true'
        self.running = True

        # Daily limits
        self.daily_limits = {
            'posts': 2,
            'likes': 50,
            'comments': 20,
            'connections': 20
        }

        # Load activity log
        self.activity_log = self._load_activity_log()

        logger.info("LinkedIn Auto-Poster initialized")
        logger.info(f"Vault: {self.vault_path}")
        logger.info(f"Session: {self.session_path}")
        logger.info(f"Dry run: {self.dry_run}")
        logger.info(f"Check interval: {check_interval}s")

        if self.dry_run:
            logger.warning("DRY RUN MODE - No posts will be published")

    def _load_activity_log(self) -> Dict:
        """Load today's activity log."""
        log_file = self.session_path / 'activity_log.json'
        today = datetime.now().strftime('%Y-%m-%d')

        if log_file.exists():
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Reset if new day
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
        """Check if within daily limit."""
        current = self.activity_log.get(action, 0)
        limit = self.daily_limits.get(action, 100)
        return current < limit

    def _increment_activity(self, action: str):
        """Increment activity counter."""
        self.activity_log[action] = self.activity_log.get(action, 0) + 1
        self._save_activity_log()

    def check_scheduled_posts(self) -> List[Dict]:
        """
        Check for scheduled posts that are ready to publish.

        Returns:
            List of post dictionaries ready to publish
        """
        ready_posts = []
        now = datetime.now()

        # Check scheduled posts JSON file
        scheduled_file = self.content_folder / 'Scheduled_Posts.json'
        if scheduled_file.exists():
            try:
                with open(scheduled_file, 'r', encoding='utf-8') as f:
                    posts = json.load(f)

                for post in posts:
                    # Check if this post is ready
                    if self._is_post_ready(post, now):
                        ready_posts.append(post)

            except Exception as e:
                logger.error(f"Error reading scheduled posts: {e}")

        # Also check Needs_Action folder for approved LinkedIn posts
        ready_posts.extend(self._check_approved_posts())

        return ready_posts

    def _is_post_ready(self, post: Dict, now: datetime) -> bool:
        """
        Check if a post is ready to publish.

        Args:
            post: Post dictionary
            now: Current datetime

        Returns:
            True if ready to publish
        """
        # Must be approved
        if post.get('status') != 'approved':
            return False

        # Must not be already posted
        if post.get('posted'):
            return False

        # Check scheduled time
        scheduled_str = post.get('scheduled_datetime', '')
        if not scheduled_str:
            return False  # No scheduled time, skip

        try:
            scheduled_time = datetime.fromisoformat(scheduled_str.replace('Z', '+00:00'))
        except:
            return False  # Invalid datetime format

        # Check if it's time to post (within 1 minute window)
        time_diff = abs((now - scheduled_time).total_seconds())
        if time_diff > 60:
            return False  # Not time yet (or missed)

        return True

    def _check_approved_posts(self) -> List[Dict]:
        """Check Approved folder for LinkedIn post files."""
        approved_posts = []

        for file in self.approved.glob('LINKEDIN_*.md'):
            try:
                content = file.read_text(encoding='utf-8')
                post_data = self._parse_linkedin_file(content, file)
                if post_data:
                    post_data['file_path'] = str(file)
                    approved_posts.append(post_data)
            except Exception as e:
                logger.error(f"Error reading {file.name}: {e}")

        return approved_posts

    def _parse_linkedin_file(self, content: str, file: Path) -> Optional[Dict]:
        """Parse LinkedIn post markdown file."""
        try:
            # Extract frontmatter
            data = {}
            lines = content.split('\n')
            in_frontmatter = False

            for line in lines:
                if line.strip() == '---':
                    in_frontmatter = not in_frontmatter
                    continue

                if in_frontmatter and ':' in line:
                    key, value = line.split(':', 1)
                    data[key.strip()] = value.strip().strip('"')

            # Must be a LinkedIn post type
            if data.get('type') != 'linkedin_post':
                return None

            # Extract content
            post_content = ""
            in_content = False
            for line in lines:
                if '## Post Content' in line or '## Content' in line:
                    in_content = True
                    continue
                if in_content:
                    if line.startswith('##'):
                        break
                    post_content += line + '\n'

            # Extract hashtags
            hashtags = []
            for line in lines:
                if '## Hashtags' in line:
                    continue
                if line.startswith('#') and 'Hashtags' not in line:
                    # Parse hashtag line
                    tag_line = line.replace('#', '').strip()
                    hashtags = [tag.strip() for tag in tag_line.split(',')]
                    break

            return {
                'content': post_content.strip(),
                'hashtags': hashtags,
                'priority': data.get('priority', 'normal'),
                'source_file': str(file)
            }

        except Exception as e:
            logger.error(f"Error parsing LinkedIn file: {e}")
            return None

    def post_to_linkedin(self, post: Dict) -> bool:
        """
        Execute LinkedIn post.

        Args:
            post: Post dictionary with content and hashtags

        Returns:
            True if successful
        """
        # Check daily limit
        if not self._check_limit('posts'):
            logger.error("Daily post limit reached!")
            return False

        content = post.get('content', '')
        hashtags = post.get('hashtags', [])

        if not content:
            logger.error("No content to post")
            return False

        if self.dry_run:
            logger.info(f"[DRY RUN] Would post to LinkedIn:")
            logger.info(f"Content: {content[:100]}...")
            logger.info(f"Hashtags: {hashtags}")
            self._increment_activity('posts')
            return True

        try:
            # Build command
            cmd = [
                sys.executable,
                'scripts/linkedin_automation.py',
                'post',
                '--content', content,
                '--hashtags', ','.join(hashtags),
                '--session-path', str(self.session_path)
            ]

            logger.info(f"Executing: {' '.join(cmd)}")

            # Execute LinkedIn automation
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=str(Path(__file__).parent.parent)
            )

            if result.returncode == 0:
                logger.info("LinkedIn post successful!")
                self._increment_activity('posts')
                self._log_post_action(post, 'success')
                return True
            else:
                logger.error(f"LinkedIn post failed: {result.stderr}")
                self._log_post_action(post, 'failed', result.stderr)
                return False

        except subprocess.TimeoutExpired:
            logger.error("LinkedIn post timed out after 5 minutes")
            self._log_post_action(post, 'timeout')
            return False
        except Exception as e:
            logger.error(f"Error posting to LinkedIn: {e}")
            self._log_post_action(post, 'error', str(e))
            return False

    def _log_post_action(self, post: Dict, status: str, error: str = ""):
        """Log post action to logs folder."""
        today = datetime.now().strftime('%Y-%m-%d')
        log_file = self.logs / f"{today}.json"

        # Load existing logs
        logs = []
        if log_file.exists():
            try:
                logs = json.loads(log_file.read_text(encoding='utf-8'))
            except:
                logs = []

        # Add new log entry
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': 'linkedin_post',
            'status': status,
            'content_preview': post.get('content', '')[:100],
            'hashtags': post.get('hashtags', []),
            'source_file': post.get('file_path', ''),
            'error': error
        }
        logs.append(log_entry)

        log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')

    def mark_post_as_done(self, post: Dict):
        """Mark a post as completed."""
        source_file = post.get('file_path')
        if source_file:
            try:
                file_path = Path(source_file)
                dest = self.done / f"DONE_{file_path.name}"
                
                # Add completion note
                content = file_path.read_text(encoding='utf-8')
                content += f"\n\n---\n**Posted at:** {datetime.now().isoformat()}\n"
                
                dest.write_text(content, encoding='utf-8')
                file_path.unlink()
                
                logger.info(f"Moved {file_path.name} to Done")
            except Exception as e:
                logger.error(f"Error marking post as done: {e}")

        # Also update scheduled posts JSON
        scheduled_file = self.content_folder / 'Scheduled_Posts.json'
        if scheduled_file.exists():
            try:
                with open(scheduled_file, 'r', encoding='utf-8') as f:
                    posts = json.load(f)

                for p in posts:
                    if p.get('content') == post.get('content'):
                        p['posted'] = True
                        p['posted_at'] = datetime.now().isoformat()

                with open(scheduled_file, 'w', encoding='utf-8') as f:
                    json.dump(posts, f, indent=2)

            except Exception as e:
                logger.error(f"Error updating scheduled posts: {e}")

    def run(self):
        """Main run loop."""
        logger.info("Starting LinkedIn Auto-Poster")

        try:
            while self.running:
                try:
                    # Check for scheduled posts
                    ready_posts = self.check_scheduled_posts()

                    if ready_posts:
                        logger.info(f"Found {len(ready_posts)} post(s) ready to publish")

                        for post in ready_posts:
                            logger.info(f"Posting: {post.get('content', '')[:50]}...")
                            
                            success = self.post_to_linkedin(post)
                            
                            if success:
                                self.mark_post_as_done(post)
                    else:
                        logger.debug("No posts ready")

                except Exception as e:
                    logger.error(f"Error in auto-post loop: {e}")

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            logger.info("Received interrupt, shutting down...")
        finally:
            self.running = False
            logger.info("LinkedIn Auto-Poster stopped")

    def stop(self):
        """Stop the auto-poster."""
        self.running = False


def main():
    """Main entry point."""
    # Get configuration from environment
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')
    session_path = os.getenv('LINKEDIN_SESSION_PATH', './linkedin_session')
    check_interval = int(os.getenv('CHECK_INTERVAL', '60'))

    # Convert to absolute paths
    vault_path = Path(vault_path).resolve()

    # Validate paths
    if not vault_path.exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)

    logger.info(f"Vault: {vault_path}")
    logger.info(f"Session: {session_path}")
    logger.info(f"Check interval: {check_interval}s")

    if os.getenv('DRY_RUN', 'true').lower() == 'true':
        logger.warning("DRY RUN MODE - No posts will be published")

    try:
        poster = LinkedInAutoPoster(
            vault_path=str(vault_path),
            session_path=session_path,
            check_interval=check_interval
        )
        poster.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
