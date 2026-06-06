#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Approval Workflow Handler - Manages human-in-the-loop approvals.

Monitors Pending_Approval folder and notifies human for decisions.
Tracks approval history and enforces expiration policies.

Usage:
    python approval_handler.py

Environment Variables:
    VAULT_PATH: Path to Obsidian vault (default: ../AI_Employee_Vault)
    NOTIFICATION_EMAIL: Email for notifications (optional)
    APPROVAL_EXPIRY_HOURS: Hours before approvals expire (default: 24)
"""

import os
import sys
import json
import shutil
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Try to import SMTP for email notifications
try:
    import smtplib
    SMTP_AVAILABLE = True
except ImportError:
    SMTP_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class ApprovalRequest:
    """Represents an approval request."""
    file_path: Path
    action_type: str
    description: str
    created: datetime
    expires: datetime
    priority: str
    details: Dict


class ApprovalHandler:
    """Handles human-in-the-loop approval workflow."""

    def __init__(self, vault_path: str, expiry_hours: int = 24):
        """
        Initialize approval handler.

        Args:
            vault_path: Path to Obsidian vault
            expiry_hours: Hours before approvals expire
        """
        self.vault_path = Path(vault_path).resolve()
        self.pending_folder = self.vault_path / 'Pending_Approval'
        self.approved_folder = self.vault_path / 'Approved'
        self.rejected_folder = self.vault_path / 'Rejected'
        self.logs_folder = self.vault_path / 'Logs'
        self.dashboard_path = self.vault_path / 'Dashboard.md'

        # Ensure folders exist
        for folder in [self.pending_folder, self.approved_folder, 
                       self.rejected_folder, self.logs_folder]:
            folder.mkdir(parents=True, exist_ok=True)

        self.expiry_hours = expiry_hours
        self.notification_email = os.getenv('NOTIFICATION_EMAIL')

        # Load approval history
        self.history = self._load_history()

        logger.info(f"Approval Handler initialized")
        logger.info(f"Vault: {self.vault_path}")
        logger.info(f"Expiry: {expiry_hours} hours")

    def _load_history(self) -> Dict:
        """Load approval history from logs."""
        history_file = self.vault_path / 'Accounting' / 'approval_history.json'
        if history_file.exists():
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {'approvals': [], 'rejects': [], 'expired': []}

    def _save_history(self):
        """Save approval history."""
        history_file = self.vault_path / 'Accounting' / 'approval_history.json'
        history_file.parent.mkdir(parents=True, exist_ok=True)
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, indent=2)

    def get_pending_approvals(self) -> List[ApprovalRequest]:
        """
        Get all pending approval requests.

        Returns:
            List of ApprovalRequest objects
        """
        requests = []

        try:
            for file in self.pending_folder.glob('*.md'):
                request = self._parse_approval_file(file)
                if request:
                    requests.append(request)
        except Exception as e:
            logger.error(f"Error getting pending approvals: {e}")

        # Sort by priority and creation time
        priority_order = {'high': 0, 'normal': 1, 'low': 2}
        requests.sort(key=lambda r: (priority_order.get(r.priority, 1), r.created))

        return requests

    def _parse_approval_file(self, file: Path) -> Optional[ApprovalRequest]:
        """
        Parse an approval request file.

        Args:
            file: Path to approval file

        Returns:
            ApprovalRequest object or None
        """
        try:
            content = file.read_text(encoding='utf-8')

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

            # Parse created and expires
            created_str = data.get('created', datetime.now().isoformat())
            expires_str = data.get('expires', '')

            try:
                created = datetime.fromisoformat(created_str.replace('Z', '+00:00'))
            except:
                created = datetime.now()

            try:
                expires = datetime.fromisoformat(expires_str.replace('Z', '+00:00'))
            except:
                expires = created + timedelta(hours=self.expiry_hours)

            # Get action details
            action_type = data.get('action', 'unknown')
            priority = data.get('priority', 'normal')

            # Extract description from content
            description = self._extract_description(content)

            return ApprovalRequest(
                file_path=file,
                action_type=action_type,
                description=description,
                created=created,
                expires=expires,
                priority=priority,
                details=data
            )

        except Exception as e:
            logger.error(f"Error parsing approval file {file.name}: {e}")
            return None

    def _extract_description(self, content: str) -> str:
        """Extract description from approval file content."""
        # Look for common sections
        sections = ['## Proposed Action', '## Description', '## Details']
        lines = content.split('\n')

        description_lines = []
        in_section = False

        for line in lines:
            if any(section in line for section in sections):
                in_section = True
                continue

            if in_section:
                if line.startswith('##') or line.startswith('---'):
                    break
                if line.strip():
                    description_lines.append(line.strip())

        return ' '.join(description_lines[:5]) if description_lines else 'Approval required'

    def check_expirations(self) -> List[ApprovalRequest]:
        """
        Check for expired approvals.

        Returns:
            List of expired requests
        """
        expired = []
        now = datetime.now()

        for request in self.get_pending_approvals():
            if request.expires < now:
                expired.append(request)
                logger.warning(f"Expired approval: {request.file_path.name}")

        return expired

    def expire_request(self, request: ApprovalRequest, reason: str = "Time limit exceeded"):
        """
        Mark a request as expired.

        Args:
            request: Approval request to expire
            reason: Reason for expiration
        """
        try:
            # Add expiration note to file
            content = request.file_path.read_text(encoding='utf-8')
            content += f"\n\n---\n**Expired:** {datetime.now().isoformat()}\n**Reason:** {reason}\n"

            # Move to Rejected folder
            dest = self.rejected_folder / f"EXPIRED_{request.file_path.name}"
            dest.write_text(content, encoding='utf-8')
            request.file_path.unlink()

            # Log expiration
            self._log_action('expired', request, reason)
            self.history['expired'].append({
                'file': request.file_path.name,
                'action': request.action_type,
                'expired_at': datetime.now().isoformat(),
                'reason': reason
            })
            self._save_history()

            logger.info(f"Expired approval request: {request.file_path.name}")

        except Exception as e:
            logger.error(f"Error expiring request: {e}")

    def approve_request(self, request: ApprovalRequest, approved_by: str = "human") -> bool:
        """
        Approve a request by moving it to Approved folder.

        Args:
            request: Approval request to approve
            approved_by: Who approved it

        Returns:
            True if successful
        """
        try:
            # Add approval timestamp
            content = request.file_path.read_text(encoding='utf-8')
            content += f"\n\n---\n**Approved by:** {approved_by}\n**Approved at:** {datetime.now().isoformat()}\n"

            # Move to Approved folder
            dest = self.approved_folder / request.file_path.name
            dest.write_text(content, encoding='utf-8')
            request.file_path.unlink()

            # Log approval
            self._log_action('approved', request, f"Approved by {approved_by}")
            self.history['approvals'].append({
                'file': request.file_path.name,
                'action': request.action_type,
                'approved_by': approved_by,
                'approved_at': datetime.now().isoformat()
            })
            self._save_history()

            logger.info(f"Approved request: {request.file_path.name}")
            return True

        except Exception as e:
            logger.error(f"Error approving request: {e}")
            return False

    def reject_request(self, request: ApprovalRequest, rejected_by: str = "human", 
                       reason: str = "") -> bool:
        """
        Reject a request by moving it to Rejected folder.

        Args:
            request: Approval request to reject
            rejected_by: Who rejected it
            reason: Reason for rejection

        Returns:
            True if successful
        """
        try:
            # Add rejection note
            content = request.file_path.read_text(encoding='utf-8')
            content += f"\n\n---\n**Rejected by:** {rejected_by}\n**Rejected at:** {datetime.now().isoformat()}\n**Reason:** {reason}\n"

            # Move to Rejected folder
            dest = self.rejected_folder / f"REJECTED_{request.file_path.name}"
            dest.write_text(content, encoding='utf-8')
            request.file_path.unlink()

            # Log rejection
            self._log_action('rejected', request, f"Rejected by {rejected_by}: {reason}")
            self.history['rejects'].append({
                'file': request.file_path.name,
                'action': request.action_type,
                'rejected_by': rejected_by,
                'rejected_at': datetime.now().isoformat(),
                'reason': reason
            })
            self._save_history()

            logger.info(f"Rejected request: {request.file_path.name}")
            return True

        except Exception as e:
            logger.error(f"Error rejecting request: {e}")
            return False

    def _log_action(self, action: str, request: ApprovalRequest, details: str):
        """Log approval action."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'request_file': request.file_path.name,
            'action_type': request.action_type,
            'details': details
        }

        # Add to daily log
        today = datetime.now().strftime('%Y-%m-%d')
        log_file = self.logs_folder / f"{today}.json"

        logs = []
        if log_file.exists():
            try:
                logs = json.loads(log_file.read_text(encoding='utf-8'))
            except:
                pass

        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')

    def send_notification(self, requests: List[ApprovalRequest]):
        """
        Send email notification for pending approvals.

        Args:
            requests: List of pending approval requests
        """
        if not requests or not self.notification_email:
            return

        if not SMTP_AVAILABLE:
            logger.warning("SMTP not available, skipping email notification")
            return

        try:
            # Create email content
            subject = f"AI Employee: {len(requests)} Approval(s) Pending"

            body = """<html>
<body>
<h2>Pending Approvals</h2>
<p>You have {count} approval request(s) waiting for review.</p>

<table border="1" cellpadding="5">
<tr>
    <th>Priority</th>
    <th>Type</th>
    <th>Description</th>
    <th>Created</th>
    <th>Expires</th>
</tr>
""".format(count=len(requests))

            for req in requests:
                priority_color = {'high': 'red', 'normal': 'orange', 'low': 'green'}
                color = priority_color.get(req.priority, 'black')

                body += f"""
<tr>
    <td style="color: {color};"><b>{req.priority.upper()}</b></td>
    <td>{req.action_type}</td>
    <td>{req.description[:100]}...</td>
    <td>{req.created.strftime('%Y-%m-%d %H:%M')}</td>
    <td>{req.expires.strftime('%Y-%m-%d %H:%M')}</td>
</tr>
"""

            body += f"""
</table>

<h3>How to Review</h3>
<ol>
    <li>Open your Obsidian vault: {self.vault_path}</li>
    <li>Navigate to <b>/Pending_Approval/</b> folder</li>
    <li>Review each request file</li>
    <li>Move to <b>/Approved/</b> to approve or <b>/Rejected/</b> to decline</li>
</ol>

<p><i>This is an automated message from your AI Employee.</i></p>
</body>
</html>
"""

            # Send email (would need SMTP configuration)
            logger.info(f"Would send notification email with {len(requests)} approvals")
            # Implementation would require SMTP server configuration
            # For now, just log

        except Exception as e:
            logger.error(f"Error sending notification: {e}")

    def update_dashboard(self):
        """Update Dashboard.md with approval status."""
        try:
            if not self.dashboard_path.exists():
                return

            content = self.dashboard_path.read_text(encoding='utf-8')

            # Count pending approvals
            pending = self.get_pending_approvals()
            high_priority = sum(1 for p in pending if p.priority == 'high')

            # Update pending approvals section
            if pending:
                pending_list = "\n".join([
                    f"- {'🔴' if p.priority == 'high' else '🟡'} [{p.action_type}] {p.file_path.name}"
                    for p in pending
                ])
                pending_section = f"### Pending Approvals ({len(pending)})\n\n{pending_list}"

                if high_priority > 0:
                    pending_section = f"⚠️ **{high_priority} high-priority approval(s) require immediate attention!**\n\n{pending_section}"
            else:
                pending_section = "### Pending Approvals\n\n*No pending approvals*"

            # Replace section in dashboard
            # This is simplified - would need proper markdown parsing
            if "## ⏳ Pending Approvals" in content:
                # Find and replace section
                start = content.find("## ⏳ Pending Approvals")
                end = content.find("\n##", start + 1)
                if end == -1:
                    end = len(content)
                content = content[:start] + f"## ⏳ Pending Approvals\n\n{pending_section}" + content[end:]

            self.dashboard_path.write_text(content, encoding='utf-8')
            logger.debug("Dashboard updated with approval status")

        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")

    def run(self, check_interval: int = 60):
        """
        Run approval handler continuously.

        Args:
            check_interval: Seconds between checks
        """
        logger.info(f"Starting Approval Handler (interval: {check_interval}s)")

        try:
            while True:
                # Check for expired approvals
                expired = self.check_expirations()
                for request in expired:
                    self.expire_request(request)

                # Get pending approvals
                pending = self.get_pending_approvals()

                # Send notifications if there are pending approvals
                if pending:
                    logger.info(f"{len(pending)} approval(s) pending")
                    self.send_notification(pending)

                # Update dashboard
                self.update_dashboard()

                # Wait for next check
                import time
                time.sleep(check_interval)

        except KeyboardInterrupt:
            logger.info("Approval Handler stopped")


def main():
    """Main entry point."""

    logging.basicConfig(level=logging.INFO) #-------
    vault_path = os.getenv('VAULT_PATH', '././AI_Employee_Vault')
    expiry_hours = int(os.getenv('APPROVAL_EXPIRY_HOURS', '24'))
    check_interval = int(os.getenv('CHECK_INTERVAL', '60'))

    vault_path = Path(vault_path).resolve()

    if not vault_path.exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)

    logger.info(f"Vault: {vault_path}")
    logger.info(f"Expiry: {expiry_hours} hours")

    try:
        handler = ApprovalHandler(
            vault_path=str(vault_path),
            expiry_hours=expiry_hours
        )
        handler.run(check_interval=check_interval)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
