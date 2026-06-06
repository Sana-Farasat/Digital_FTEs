#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Base Watcher - Abstract template for all AI Employee watchers.

All watchers inherit from this base class and implement:
- check_for_updates(): Return list of new items to process
- create_action_file(item): Create .md file in Needs_Action folder

Usage:
    python base_watcher.py  # Will fail (abstract), use concrete implementations
"""

import time
import logging
import os
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Any, Optional
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('watcher.log', encoding='utf-8')
    ]
)


class BaseWatcher(ABC):
    """Abstract base class for all watchers."""
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        self.logger = logging.getLogger(self.__class__.__name__)
        self.processed_ids = set()
        self.running = False
        
        # Ensure Needs_Action folder exists
        self.needs_action.mkdir(parents=True, exist_ok=True)
        
        # Load previously processed IDs if available
        self._load_processed_ids()
    
    def _load_processed_ids(self):
        """Load previously processed item IDs to avoid duplicates."""
        state_file = self.vault_path / '.watcher_state.json'
        if state_file.exists():
            try:
                with open(state_file, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    self.processed_ids = set(state.get('processed_ids', []))
                self.logger.info(f"Loaded {len(self.processed_ids)} previously processed IDs")
            except Exception as e:
                self.logger.warning(f"Could not load state file: {e}")
    
    def _save_processed_ids(self):
        """Save processed item IDs to avoid duplicates on restart."""
        state_file = self.vault_path / '.watcher_state.json'
        try:
            # Limit to last 1000 IDs to prevent unbounded growth
            if len(self.processed_ids) > 1000:
                self.processed_ids = set(list(self.processed_ids)[-1000:])
            
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump({'processed_ids': list(self.processed_ids)}, f, indent=2)
        except Exception as e:
            self.logger.warning(f"Could not save state file: {e}")
    
    @abstractmethod
    def check_for_updates(self) -> List[Any]:
        """
        Check for new items to process.
        
        Returns:
            List of new items (format depends on watcher type)
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item: Any) -> Optional[Path]:
        """
        Create a .md action file in the Needs_Action folder.
        
        Args:
            item: Item to create action file for
            
        Returns:
            Path to created file, or None if failed
        """
        pass
    
    def run(self):
        """Main run loop - continuously checks for updates."""
        self.running = True
        self.logger.info(f"Starting {self.__class__.__name__}")
        self.logger.info(f"Vault path: {self.vault_path}")
        self.logger.info(f"Check interval: {self.check_interval}s")
        
        try:
            while self.running:
                try:
                    items = self.check_for_updates()
                    if items:
                        self.logger.info(f"Found {len(items)} new item(s)")
                        for item in items:
                            try:
                                filepath = self.create_action_file(item)
                                if filepath:
                                    self.logger.info(f"Created action file: {filepath.name}")
                            except Exception as e:
                                self.logger.error(f"Error creating action file: {e}")
                    
                    # Save state periodically
                    self._save_processed_ids()
                    
                except Exception as e:
                    self.logger.error(f"Error in check loop: {e}")
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Received interrupt, shutting down...")
        finally:
            self._save_processed_ids()
            self.running = False
            self.logger.info(f"{self.__class__.__name__} stopped")
    
    def stop(self):
        """Stop the watcher loop."""
        self.running = False
    
    def generate_frontmatter(self, item_type: str, **kwargs) -> str:
        """
        Generate YAML frontmatter for action files.
        
        Args:
            item_type: Type of item (email, whatsapp, file_drop, etc.)
            **kwargs: Additional frontmatter fields
            
        Returns:
            YAML frontmatter string
        """
        frontmatter = ["---"]
        frontmatter.append(f"type: {item_type}")
        frontmatter.append(f"received: {datetime.now().isoformat()}")
        frontmatter.append("status: pending")
        
        for key, value in kwargs.items():
            if value is not None:
                frontmatter.append(f"{key}: {value}")
        
        frontmatter.append("---")
        return "\n".join(frontmatter)
    
    def sanitize_filename(self, name: str) -> str:
        """
        Sanitize a string for use as a filename.
        
        Args:
            name: Original name
            
        Returns:
            Sanitized filename-safe string
        """
        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|？*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        return name.strip()


if __name__ == "__main__":
    print("BaseWatcher is an abstract class.")
    print("Use concrete implementations like GmailWatcher or FilesystemWatcher.")
