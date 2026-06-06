#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Audit Logger - Comprehensive logging for AI Employee

Logs all actions taken by the AI Employee:
- Who (which agent/watcher)
- What (action type, description)
- When (timestamp)
- Result (success/failure)
- Context (file, target, etc.)

Usage:
    import audit_logger
    
    audit_logger.log_action(
        agent='gmail_watcher',
        action='email_read',
        target='john@example.com',
        result='success'
    )

    # Query audit log
    audit_logger.query_logs(agent='gmail_watcher', days=1)
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import threading

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AuditLogger:
    """Comprehensive audit logger."""
    
    def __init__(self, log_dir: str = None):
        self.log_dir = Path(log_dir or '../AI_Employee_Vault/Logs/Audit')
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_log_file = self.log_dir / f"audit_{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        self.lock = threading.Lock()
        
        # In-memory cache for recent logs
        self.recent_logs: List[Dict] = []
        self.max_cache_size = 1000
    
    def log_action(self, agent: str, action: str, target: str = None,
                result: str = 'success', details: Dict = None,
                duration_ms: int = None):
        """Log an action."""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'agent': agent,
            'action': action,
            'target': target,
            'result': result,
            'duration_ms': duration_ms,
            'details': details or {}
        }
        
        with self.lock:
            # Write to file
            try:
                with open(self.current_log_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(entry, default=str) + '\n')
            except Exception as e:
                logger.error(f"Failed to write audit log: {e}")
            
            # Add to cache
            self.recent_logs.append(entry)
            if len(self.recent_logs) > self.max_cache_size:
                self.recent_logs = self.recent_logs[-self.max_cache_size:]
        
        logger.info(f"[AUDIT] {agent}::{action} -> {result}")
    
    def query_logs(self, agent: str = None, action: str = None,
                  result: str = None, target: str = None,
                  days: int = 1, limit: int = 100) -> List[Dict]:
        """Query audit logs."""
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        results = []
        
        # Check cache first
        for entry in self.recent_logs:
            if entry['timestamp'] < cutoff:
                continue
            if not self._matches(entry, agent, action, result, target):
                continue
            results.append(entry)
            if len(results) >= limit:
                break
        
        # If not enough in cache, check files
        if len(results) < limit:
            logs_by_date = defaultdict(list)
            for i in range(days + 1):
                date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
                log_file = self.log_dir / f"audit_{date}.jsonl"
                if log_file.exists():
                    try:
                        with open(log_file, 'r', encoding='utf-8') as f:
                            for line in f:
                                try:
                                    entry = json.loads(line)
                                    if self._matches(entry, agent, action, result, target):
                                        results.append(entry)
                                        if len(results) >= limit:
                                            break
                                except json.JSONDecodeError:
                                    continue
                    except Exception as e:
                        logger.warning(f"Could not read {log_file}: {e}")
        
        return results[:limit]
    
    def _matches(self, entry: Dict, agent: str, action: str, 
               result: str, target: str) -> bool:
        """Check if entry matches filters."""
        if agent and entry.get('agent') != agent:
            return False
        if action and entry.get('action') != action:
            return False
        if result and entry.get('result') != result:
            return False
        if target and entry.get('target') != target:
            return False
        return True
    
    def get_summary(self, days: int = 1) -> Dict:
        """Get summary statistics."""
        logs = self.query_logs(days=days, limit=10000)
        
        by_agent = defaultdict(int)
        by_action = defaultdict(int)
        by_result = defaultdict(int)
        
        for entry in logs:
            by_agent[entry.get('agent', 'unknown')] += 1
            by_action[entry.get('action', 'unknown')] += 1
            by_result[entry.get('result', 'unknown')] += 1
        
        return {
            'total_actions': len(logs),
            'by_agent': dict(by_agent),
            'by_action': dict(by_action),
            'by_result': dict(by_result),
            'success_rate': by_result.get('success', 0) / max(len(logs), 1) * 100,
            'date_range': f"Last {days} day(s)"
        }
    
    def get_daily_report(self, date: datetime = None) -> str:
        """Generate daily audit report."""
        if date is None:
            date = datetime.now()
        
        date_str = date.strftime('%Y-%m-%d')
        log_file = self.log_dir / f"audit_{date_str}.jsonl"
        
        if not log_file.exists():
            return f"No audit logs found for {date_str}"
        
        logs = []
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        logs.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            return f"Error reading logs: {e}"
        
        # Generate summary
        summary = self._summarize_logs(logs)
        
        return f"""# Audit Report - {date_str}

## Summary
- Total Actions: {summary['total']}
- Success Rate: {summary['success_rate']:.1f}%
- Failed Actions: {summary['failed']}

## By Agent
{self._format_dict(summary['by_agent'])}

## By Action Type
{self._format_dict(summary['by_action'])}

## Failed Actions
{self._format_list(summary['failed_actions'][:10])}

---
*Generated by AI Employee Audit System*
"""
    
    def _summarize_logs(self, logs: List[Dict]) -> Dict:
        """Summarize logs."""
        by_agent = defaultdict(int)
        by_action = defaultdict(int)
        failed = []
        
        for entry in logs:
            by_agent[entry.get('agent', 'unknown')] += 1
            by_action[entry.get('action', 'unknown')] += 1
            if entry.get('result') == 'failed':
                failed.append(entry)
        
        return {
            'total': len(logs),
            'success': sum(1 for l in logs if l.get('result') == 'success'),
            'failed': len(failed),
            'success_rate': sum(1 for l in logs if l.get('result') == 'success') / max(len(logs), 1) * 100,
            'by_agent': dict(by_agent),
            'by_action': dict(by_action),
            'failed_actions': failed
        }
    
    def _format_dict(self, d: Dict) -> str:
        """Format dictionary as list."""
        if not d:
            return "- (none)"
        return '\n'.join(f"- {k}: {v}" for k, v in sorted(d.items(), key=lambda x: -x[1]))
    
    def _format_list(self, items: List) -> str:
        """Format list."""
        if not items:
            return "- (none)"
        return '\n'.join(f"- {i.get('agent')}::{i.get('action')}: {i.get('details', {}).get('error', 'Unknown')}" for i in items)


# Global instance
_global_logger: Optional[AuditLogger] = None


def get_audit_logger(log_dir: str = None) -> AuditLogger:
    """Get global audit logger."""
    global _global_logger
    if _global_logger is None:
        _global_logger = AuditLogger(log_dir)
    return _global_logger


# Convenience functions
def log_action(agent: str, action: str, target: str = None,
               result: str = 'success', details: Dict = None,
               duration_ms: int = None):
    """Log an action."""
    get_audit_logger().log_action(agent, action, target, result, details, duration_ms)


def query_logs(agent: str = None, action: str = None, result: str = None,
               target: str = None, days: int = 1, limit: int = 100) -> List[Dict]:
    """Query audit logs."""
    return get_audit_logger().query_logs(agent, action, result, target, days, limit)


def get_summary(days: int = 1) -> Dict:
    """Get audit summary."""
    return get_audit_logger().get_summary(days)


def generate_report(date: str = None) -> str:
    """Generate audit report."""
    dt = datetime.strptime(date, '%Y-%m-%d') if date else None
    return get_audit_logger().get_daily_report(dt)


if __name__ == '__main__':
    # Test audit logger
    logger = get_audit_logger()
    
    # Log some test actions
    log_action('gmail_watcher', 'email_read', 'john@example.com', 'success')
    log_action('odoo_mcp', 'invoice_create', 'INV/001', 'success')
    log_action('linkedin_poster', 'post_publish', 'post_123', 'failed', {'error': 'Rate limited'})
    
    # Get summary
    summary = get_summary()
    print(json.dumps(summary, indent=2))
    
    # Generate report
    report = generate_report()
    print(report)