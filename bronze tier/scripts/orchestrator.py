#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrator - Master process for AI Employee.

Coordinates watchers, triggers Claude Code, and manages task flow.

Features:
- Monitors Needs_Action folder for new items
- Triggers Claude Code to process items
- Updates Dashboard.md with status
- Manages approval workflow
- Logs all actions

Usage:
    python orchestrator.py

Environment Variables:
    VAULT_PATH: Path to Obsidian vault (default: ../AI_Employee_Vault)
    CLAUDE_MODEL: Claude model to use (default: claude-3-5-sonnet-20241022)
    CHECK_INTERVAL: Seconds between checks (default: 30)
    DRY_RUN: If 'true', log only, don't execute actions (default: false)
    MAX_ITERATIONS: Max Ralph Wiggum loop iterations (default: 10)
"""

import os
import sys
import subprocess
import json
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict
import shutil

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('orchestrator.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


class Orchestrator:
    """Main orchestrator for AI Employee."""
    
    def __init__(self, vault_path: str, check_interval: int = 30):
        """
        Initialize orchestrator.
        
        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks
        """
        self.vault_path = Path(vault_path).resolve()
        self.check_interval = check_interval
        self.running = False
        
        # Define folders
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.briefings = self.vault_path / 'Briefings'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure all folders exist
        for folder in [self.inbox, self.needs_action, self.plans, 
                       self.pending_approval, self.approved, self.rejected,
                       self.done, self.logs, self.briefings]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Configuration
        self.claude_model = os.getenv('CLAUDE_MODEL', 'claude-3-5-sonnet-20241022')
        self.dry_run = os.getenv('DRY_RUN', 'false').lower() == 'true'
        self.max_iterations = int(os.getenv('MAX_ITERATIONS', '10'))
        
        # State tracking
        self.processing_files = set()
        self.current_task = None
        
        logger.info(f"Orchestrator initialized")
        logger.info(f"Vault: {self.vault_path}")
        logger.info(f"Check interval: {check_interval}s")
        if self.dry_run:
            logger.info("DRY RUN MODE - No external actions will execute")
    
    def run(self):
        """Main run loop."""
        self.running = True
        logger.info("Starting Orchestrator")
        
        try:
            while self.running:
                try:
                    # Check for approved actions
                    self.process_approved_actions()
                    
                    # Check for new items in Needs_Action
                    self.process_needs_action()
                    
                    # Update dashboard
                    self.update_dashboard()
                    
                except Exception as e:
                    logger.error(f"Error in orchestration loop: {e}")
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            logger.info("Received interrupt, shutting down...")
        finally:
            self.running = False
            logger.info("Orchestrator stopped")
    
    def process_needs_action(self):
        """Process items in Needs_Action folder."""
        try:
            # Get all .md files in Needs_Action
            files = list(self.needs_action.glob('*.md'))
            
            if not files:
                return
            
            logger.info(f"Found {len(files)} file(s) in Needs_Action")
            
            for file in files:
                if file.name in self.processing_files:
                    continue
                
                logger.info(f"Processing: {file.name}")
                self.processing_files.add(file.name)
                
                try:
                    # Trigger Claude Code to process this file
                    self.trigger_claude_for_file(file)
                except Exception as e:
                    logger.error(f"Error processing {file.name}: {e}")
                finally:
                    self.processing_files.discard(file.name)
                    
        except Exception as e:
            logger.error(f"Error in process_needs_action: {e}")
    
    def process_approved_actions(self):
        """Process approved actions from Approved folder."""
        try:
            files = list(self.approved.glob('*.md'))
            
            if not files:
                return
            
            logger.info(f"Found {len(files)} approved action(s)")
            
            for file in files:
                logger.info(f"Executing approved action: {file.name}")
                
                try:
                    # Read the approval file
                    content = file.read_text(encoding='utf-8')
                    action_data = self.parse_approval_file(content)
                    
                    if self.dry_run:
                        logger.info(f"[DRY RUN] Would execute: {action_data.get('action', 'unknown')}")
                    else:
                        # Execute the action via MCP or direct script
                        self.execute_action(action_data)
                    
                    # Move to Done after execution
                    dest = self.done / file.name
                    shutil.move(str(file), str(dest))
                    logger.info(f"Moved {file.name} to Done")
                    
                    # Log the action
                    self.log_action({
                        'type': 'approval_executed',
                        'file': file.name,
                        'action': action_data.get('action'),
                        'result': 'success'
                    })
                    
                except Exception as e:
                    logger.error(f"Error executing approved action: {e}")
                    # Move to a special folder for failed executions
                    failed_folder = self.vault_path / 'Failed_Execution'
                    failed_folder.mkdir(exist_ok=True)
                    shutil.move(str(file), str(failed_folder / file.name))
                    
        except Exception as e:
            logger.error(f"Error in process_approved_actions: {e}")
    
    def trigger_claude_for_file(self, file: Path):
        """
        Trigger Claude Code to process a file.
        
        Args:
            file: Path to file in Needs_Action
        """
        logger.info(f"Triggering Claude Code for: {file.name}")
        
        # Create a prompt file for Claude
        prompt = f"""
You are processing an item from the AI Employee Needs_Action folder.

File: {file.name}
Path: {file}

Please:
1. Read the file content
2. Understand what action is needed
3. Create a plan in /Plans/ folder with checkboxes
4. Execute non-sensitive actions
5. Create approval requests for sensitive actions
6. Update the Dashboard when complete
7. Move this file to /Done/ when all actions are complete

Refer to Company_Handbook.md for rules and thresholds.
"""
        
        prompt_file = self.vault_path / '.claude_prompt.md'
        prompt_file.write_text(prompt, encoding='utf-8')
        
        # Log the trigger
        self.log_action({
            'type': 'claude_triggered',
            'file': file.name,
            'prompt_file': str(prompt_file)
        })
        
        if self.dry_run:
            logger.info("[DRY RUN] Would trigger Claude Code")
            return
        
        # Option 1: Use subprocess to call Claude Code (if available)
        # Uncomment if Claude Code CLI is installed
        # try:
        #     result = subprocess.run(
        #         ['claude', '-p', prompt, '--cwd', str(self.vault_path)],
        #         capture_output=True,
        #         text=True,
        #         timeout=300
        #     )
        #     logger.info(f"Claude output: {result.stdout[:500]}")
        # except subprocess.TimeoutExpired:
        #     logger.warning("Claude Code timed out after 5 minutes")
        # except FileNotFoundError:
        #     logger.warning("Claude Code CLI not found - manual processing required")
        
        # Option 2: Just log that manual Claude processing is needed
        logger.info(f"Manual Claude processing required: Read {prompt_file}")
    
    def execute_action(self, action_data: Dict):
        """
        Execute an approved action.
        
        Args:
            action_data: Parsed action data from approval file
        """
        action_type = action_data.get('action')
        
        if action_type == 'send_email':
            self.execute_send_email(action_data)
        elif action_type == 'payment':
            self.execute_payment(action_data)
        elif action_type == 'post_social':
            self.execute_social_post(action_data)
        else:
            logger.warning(f"Unknown action type: {action_type}")
    
    def execute_send_email(self, action_data: Dict):
        """Execute approved email send."""
        logger.info(f"Sending email to: {action_data.get('to')}")
        # Implementation would use Email MCP or SMTP
        # For now, just log
        logger.info("Email send not yet implemented - would use Email MCP")
    
    def execute_payment(self, action_data: Dict):
        """Execute approved payment."""
        logger.info(f"Processing payment: ${action_data.get('amount')} to {action_data.get('recipient')}")
        # Implementation would use Banking MCP
        logger.info("Payment execution not yet implemented - would use Banking MCP")
    
    def execute_social_post(self, action_data: Dict):
        """Execute approved social media post."""
        logger.info(f"Posting to: {action_data.get('platform')}")
        # Implementation would use Social Media MCP
        logger.info("Social post not yet implemented - would use Social MCP")
    
    def parse_approval_file(self, content: str) -> Dict:
        """
        Parse an approval request file.
        
        Args:
            content: File content
            
        Returns:
            Parsed action data
        """
        # Simple YAML-like parsing
        data = {}
        lines = content.split('\n')
        in_frontmatter = False
        
        for line in lines:
            if line.strip() == '---':
                in_frontmatter = not in_frontmatter
                continue
            
            if in_frontmatter and ':' in line:
                key, value = line.split(':', 1)
                data[key.strip()] = value.strip()
        
        return data
    
    def update_dashboard(self):
        """Update Dashboard.md with current status."""
        try:
            if not self.dashboard.exists():
                logger.warning("Dashboard.md not found")
                return
            
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Count items in each folder
            needs_action_count = len(list(self.needs_action.glob('*.md')))
            pending_count = len(list(self.pending_approval.glob('*.md')))
            approved_count = len(list(self.approved.glob('*.md')))
            done_count = len(list(self.done.glob('*.md')))
            
            # Update status line
            status = "🟢 Running" if self.running else "🔴 Stopped"
            content = content.replace(
                "**System Status:** 🟡 Initializing",
                f"**System Status:** {status}"
            )
            
            # Update timestamp
            content = content.replace(
                "last_updated: 2026-03-17T00:00:00Z",
                f"last_updated: {datetime.now().isoformat()}Z"
            )
            
            # Update inbox status table
            old_table = "| /Needs_Action | 0 |"
            new_table = f"| /Needs_Action | {needs_action_count} |"
            content = content.replace(old_table, new_table)
            
            old_table = "| /Pending_Approval | 0 |"
            new_table = f"| /Pending_Approval | {pending_count} |"
            content = content.replace(old_table, new_table)
            
            # Update system health
            content = content.replace(
                "| Orchestrator | 🟡 Not Running | - |",
                f"| Orchestrator | {status} | {datetime.now().strftime('%H:%M')} |"
            )
            
            self.dashboard.write_text(content, encoding='utf-8')
            logger.debug("Dashboard updated")
            
        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")
    
    def log_action(self, action_data: Dict):
        """
        Log an action to the logs folder.
        
        Args:
            action_data: Action data to log
        """
        try:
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
                **action_data
            }
            logs.append(log_entry)
            
            # Save logs
            log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')
            
        except Exception as e:
            logger.error(f"Error logging action: {e}")
    
    def stop(self):
        """Stop the orchestrator."""
        self.running = False


def main():
    """Main entry point."""
    vault_path = os.getenv('VAULT_PATH', '../AI_Employee_Vault')
    check_interval = int(os.getenv('CHECK_INTERVAL', '30'))
    
    vault_path = Path(vault_path).resolve()
    
    if not vault_path.exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    logger.info(f"Vault: {vault_path}")
    logger.info(f"Check interval: {check_interval}s")
    
    try:
        orchestrator = Orchestrator(
            vault_path=str(vault_path),
            check_interval=check_interval
        )
        orchestrator.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
