#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ralph Wiggum Stop Hook - Persistence loop for Claude Code.

This plugin intercepts Claude Code's exit and re-injects prompts until
tasks are complete, enabling autonomous multi-step task completion.

Based on: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum

Usage:
    # Start a Ralph loop
    python ralph_wiggum.py "Process all files in /Needs_Action, move to /Done when complete" \\
        --vault-path "./AI_Employee_Vault" \\
        --max-iterations 10

Features:
- Blocks Claude from exiting until task is complete
- Re-injects prompt if task file not in /Done
- Tracks iteration count
- Supports file-movement completion detection
- Logs all iterations
"""

import os
import sys
import argparse
import json
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('ralph_wiggum.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


class RalphWiggumHook:
    """
    Ralph Wiggum Stop Hook for Claude Code persistence.
    
    This hook:
    1. Monitors a task state file
    2. Blocks Claude from exiting until task is complete
    3. Re-injects the prompt if task is incomplete
    """
    
    def __init__(
        self,
        prompt: str,
        vault_path: str,
        max_iterations: int = 10,
        completion_signal: Optional[str] = None
    ):
        """
        Initialize Ralph Wiggum hook.
        
        Args:
            prompt: The task prompt for Claude
            vault_path: Path to Obsidian vault
            max_iterations: Maximum loop iterations
            completion_signal: Optional signal string to detect completion
        """
        self.prompt = prompt
        self.vault_path = Path(vault_path).resolve()
        self.max_iterations = max_iterations
        self.completion_signal = completion_signal or "TASK_COMPLETE"
        
        # State tracking
        self.current_iteration = 0
        self.task_state_file = self.vault_path / '.task_state.json'
        self.done_folder = self.vault_path / 'Done'
        self.needs_action_folder = self.vault_path / 'Needs_Action'
        
        # Ensure folders exist
        self.done_folder.mkdir(parents=True, exist_ok=True)
        self.needs_action_folder.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Ralph Wiggum Hook initialized")
        logger.info(f"Vault: {self.vault_path}")
        logger.info(f"Max iterations: {max_iterations}")
        logger.info(f"Completion signal: {self.completion_signal}")
    
    def is_task_complete(self) -> bool:
        """
        Check if the current task is complete.
        
        Completion criteria:
        1. Task state file shows 'completed' status, OR
        2. All files moved from Needs_Action to Done, OR
        3. Claude output contains completion signal
        
        Returns:
            True if task is complete
        """
        # Check state file
        if self.task_state_file.exists():
            try:
                state = json.loads(self.task_state_file.read_text(encoding='utf-8'))
                if state.get('status') == 'completed':
                    logger.info("Task marked complete in state file")
                    return True
            except Exception as e:
                logger.warning(f"Could not read state file: {e}")
        
        # Check if Needs_Action is empty (all files processed)
        needs_action_files = list(self.needs_action_folder.glob('*.md'))
        if not needs_action_files:
            logger.info("Needs_Action folder is empty - task complete")
            return True
        
        # Check for completion signal in recent output
        # (This would be set by Claude's output)
        output_file = self.vault_path / '.claude_output.md'
        if output_file.exists():
            content = output_file.read_text(encoding='utf-8')
            if self.completion_signal in content:
                logger.info(f"Completion signal found in output")
                return True
        
        return False
    
    def should_continue(self) -> bool:
        """
        Check if we should continue the loop.
        
        Returns:
            True if iterations remaining and task incomplete
        """
        if self.current_iteration >= self.max_iterations:
            logger.warning(f"Max iterations ({self.max_iterations}) reached")
            return False
        
        if self.is_task_complete():
            return False
        
        return True
    
    def prepare_next_iteration(self) -> str:
        """
        Prepare the prompt for the next iteration.
        
        Returns:
            Prompt to inject for next iteration
        """
        self.current_iteration += 1
        
        # Build context from current state
        needs_action_files = list(self.needs_action_folder.glob('*.md'))
        done_files = list(self.done_folder.glob('*.md'))
        
        context = f"""
## Ralph Wiggum Loop - Iteration {self.current_iteration}/{self.max_iterations}

**Status:** Task incomplete, continuing...

**Files remaining in Needs_Action:** {len(needs_action_files)}
**Files completed in Done:** {len(done_files)}

**Original Task:**
{self.prompt}

**Instructions:**
1. Review what was accomplished in the previous iteration
2. Identify what remains incomplete
3. Continue working on the task
4. When ALL work is complete, output "{self.completion_signal}" or move all files to /Done

---
"""
        return context + self.prompt
    
    def save_state(self, status: str, iteration: int, notes: str = ""):
        """
        Save current state to state file.
        
        Args:
            status: Current status (running, completed, failed)
            iteration: Current iteration number
            notes: Optional notes
        """
        state = {
            'status': status,
            'iteration': iteration,
            'max_iterations': self.max_iterations,
            'prompt': self.prompt,
            'notes': notes,
            'last_updated': datetime.now().isoformat()
        }
        
        try:
            self.task_state_file.write_text(
                json.dumps(state, indent=2),
                encoding='utf-8'
            )
        except Exception as e:
            logger.error(f"Could not save state: {e}")
    
    def run_loop(self, claude_command: Optional[str] = None):
        """
        Run the Ralph Wiggum loop.
        
        Args:
            claude_command: Optional Claude CLI command to execute
        """
        logger.info("Starting Ralph Wiggum loop")
        self.save_state('running', 0, 'Starting task')
        
        while self.should_continue():
            logger.info(f"Starting iteration {self.current_iteration + 1}")
            
            # Prepare prompt for this iteration
            prompt = self.prepare_next_iteration()
            
            # Save prompt to file for Claude to read
            prompt_file = self.vault_path / '.ralph_prompt.md'
            prompt_file.write_text(prompt, encoding='utf-8')
            
            if claude_command:
                # Execute Claude command
                logger.info(f"Executing: {claude_command}")
                try:
                    result = os.system(claude_command)
                    if result != 0:
                        logger.warning(f"Claude exited with code {result}")
                except Exception as e:
                    logger.error(f"Error executing Claude: {e}")
            else:
                # Just wait for external Claude processing
                logger.info(f"Prompt written to: {prompt_file}")
                logger.info("Waiting for Claude processing (manual or external)...")
                
                # Wait for processing (would be replaced with actual Claude call)
                time.sleep(5)
            
            # Check if complete
            if self.is_task_complete():
                logger.info("Task complete!")
                self.save_state('completed', self.current_iteration, 'Task finished successfully')
                break
            
            # Save state for next iteration
            self.save_state('running', self.current_iteration, 'Continuing to next iteration')
        
        # Final state
        if not self.is_task_complete():
            logger.warning("Task incomplete after max iterations")
            self.save_state('incomplete', self.current_iteration, 'Max iterations reached')
        
        logger.info("Ralph Wiggum loop finished")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Ralph Wiggum Stop Hook for Claude Code persistence',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python ralph_wiggum.py "Process all files in Needs_Action" --vault-path "./AI_Employee_Vault"
  
  # With max iterations
  python ralph_wiggum.py "Generate invoices" --max-iterations 5
  
  # With custom completion signal
  python ralph_wiggum.py "Send emails" --completion-signal "ALL_EMAILS_SENT"
        """
    )
    
    parser.add_argument(
        'prompt',
        help='Task prompt for Claude'
    )
    parser.add_argument(
        '--vault-path',
        default='../AI_Employee_Vault',
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--max-iterations',
        type=int,
        default=10,
        help='Maximum loop iterations (default: 10)'
    )
    parser.add_argument(
        '--completion-signal',
        default='TASK_COMPLETE',
        help='Signal string to detect completion (default: TASK_COMPLETE)'
    )
    parser.add_argument(
        '--claude-command',
        help='Claude CLI command to execute (optional)'
    )
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    hook = RalphWiggumHook(
        prompt=args.prompt,
        vault_path=str(vault_path),
        max_iterations=args.max_iterations,
        completion_signal=args.completion_signal
    )
    
    hook.run_loop(claude_command=args.claude_command)


if __name__ == "__main__":
    main()
