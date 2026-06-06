#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Error Handler and Graceful Degradation

Provides error handling for the AI Employee with:
- Automatic retry with exponential backoff
- Fallback mechanisms
- Error logging and alerts
- Circuit breaker pattern

Usage:
    import error_handler
    
    @error_handler.with_retry(max_attempts=3, backoff_factor=2)
    def my_function():
        pass
    
    # Use circuit breaker
    with error_handler.circuit_breaker('odoo', failure_threshold=5):
        call_external_service()
"""

import os
import sys
import time
import logging
import json
import traceback
import functools
from pathlib import Path
from datetime import datetime, timedelta
from typing import Callable, Any, Optional, Dict, List
from threading import Lock
from collections import defaultdict

logger = logging.getLogger(__name__)


class CircuitBreaker:
    """Circuit breaker pattern implementation."""
    
    def __init__(self, name: str, failure_threshold: int = 5, 
                 timeout_seconds: int = 60, success_threshold: int = 2):
        self.name = name
        self.failure_threshold = failure_threshold
        self.timeout_seconds = timeout_seconds
        self.success_threshold = success_threshold
        
        self.failures = 0
        self.successes = 0
        self.last_failure_time: Optional[datetime] = None
        self.state = "closed"  # closed, open, half_open
        self.lock = Lock()
    
    def is_available(self) -> bool:
        """Check if service is available."""
        with self.lock:
            if self.state == "closed":
                return True
            
            if self.state == "open":
                if self.last_failure_time:
                    elapsed = (datetime.now() - self.last_failure_time).total_seconds()
                    if elapsed >= self.timeout_seconds:
                        self.state = "half_open"
                        self.successes = 0
                        logger.info(f"Circuit breaker '{self.name}' now half-open")
                        return True
                return False
            
            # half_open
            return self.successes >= self.success_threshold
    
    def record_success(self):
        """Record a successful call."""
        with self.lock:
            if self.state == "half_open":
                self.successes += 1
                if self.successes >= self.success_threshold:
                    self.state = "closed"
                    self.failures = 0
                    logger.info(f"Circuit breaker '{self.name}' closed")
            else:
                self.failures = 0
    
    def record_failure(self, error: Exception = None):
        """Record a failed call."""
        with self.lock:
            self.failures += 1
            self.last_failure_time = datetime.now()
            
            if self.state == "half_open":
                self.state = "open"
                logger.warning(f"Circuit breaker '{self.name}' opened after half-open failure")
            elif self.failures >= self.failure_threshold:
                self.state = "open"
                logger.warning(f"Circuit breaker '{self.name}' opened after {self.failures} failures")


class ErrorHandler:
    """Centralized error handling for AI Employee."""
    
    def __init__(self, log_dir: str = None):
        self.log_dir = Path(log_dir or './error_logs')
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Circuit breakers for each service
        self.breakers: Dict[str, CircuitBreaker] = {}
        
        # Error history
        self.error_history: List[Dict] = []
        self.error_history_file = self.log_dir / 'error_history.json'
        self._load_error_history()
    
    def _load_error_history(self):
        """Load previous error history."""
        if self.error_history_file.exists():
            try:
                self.error_history = json.loads(
                    self.error_history_file.read_text(encoding='utf-8')
                )
            except Exception:
                self.error_history = []
    
    def _save_error_history(self):
        """Save error history."""
        try:
            # Keep last 100 errors
            self.error_history = self.error_history[-100:]
            self.error_history_file.write_text(
                json.dumps(self.error_history, indent=2, default=str),
                encoding='utf-8'
            )
        except Exception as e:
            logger.error(f"Failed to save error history: {e}")
    
    def get_breaker(self, name: str) -> CircuitBreaker:
        """Get or create circuit breaker."""
        if name not in self.breakers:
            self.breakers[name] = CircuitBreaker(name)
        return self.breakers[name]
    
    def record_error(self, service: str, operation: str, 
                     error: Exception, context: Dict = None):
        """Record an error."""
        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'service': service,
            'operation': operation,
            'error_type': type(error).__name__,
            'error_message': str(error),
            'traceback': traceback.format_exc(),
            'context': context or {}
        }
        
        self.error_history.append(error_entry)
        self._save_error_history()
        
        # Log to file
        log_file = self.log_dir / f"errors_{datetime.now().strftime('%Y-%m-%d')}.log"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"Time: {error_entry['timestamp']}\n")
            f.write(f"Service: {service}\n")
            f.write(f"Operation: {operation}\n")
            f.write(f"Error: {error_entry['error_message']}\n")
            f.write(f"{'='*60}\n")
        
        # Update circuit breaker
        breaker = self.get_breaker(service)
        breaker.record_failure(error)
        
        logger.error(f"Error in {service}.{operation}: {error}")
    
    def record_success(self, service: str):
        """Record a successful operation."""
        breaker = self.get_breaker(service)
        breaker.record_success()
    
    def is_service_available(self, service: str) -> bool:
        """Check if service is available."""
        breaker = self.get_breaker(service)
        return breaker.is_available()
    
    def get_error_summary(self, hours: int = 24) -> Dict:
        """Get error summary for the last N hours."""
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        recent_errors = [
            e for e in self.error_history 
            if e['timestamp'] >= cutoff
        ]
        
        by_service = defaultdict(int)
        by_type = defaultdict(int)
        
        for e in recent_errors:
            by_service[e['service']] += 1
            by_type[e['error_type']] += 1
        
        return {
            'total_errors': len(recent_errors),
            'by_service': dict(by_service),
            'by_type': dict(by_type),
            'services_down': [
                name for name, breaker in self.breakers.items()
                if not breaker.is_available()
            ]
        }


def with_retry(max_attempts: int = 3, backoff_factor: float = 2.0,
               exceptions: tuple = (Exception,)):
    """
    Decorator for retry with exponential backoff.
    
    Usage:
        @error_handler.with_retry(max_attempts=3, backoff_factor=2)
        def my_function():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts:
                        wait_time = backoff_factor ** (attempt - 1)
                        logger.warning(
                            f"Attempt {attempt}/{max_attempts} failed for {func.__name__}: {e}. "
                            f"Retrying in {wait_time:.1f}s..."
                        )
                        time.sleep(wait_time)
                    else:
                        logger.error(
                            f"All {max_attempts} attempts failed for {func.__name__}: {e}"
                        )
            
            raise last_exception
        
        return wrapper
    return decorator


def with_circuit_breaker(breaker_name: str, failure_threshold: int = 5):
    """
    Decorator for circuit breaker pattern.
    
    Usage:
        @error_handler.with_circuit_breaker('odoo')
        def call_odoo():
            pass
    """
    global_error_handler = None
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            global _global_error_handler
            if global_error_handler is None:
                return func(*args, **kwargs)
            
            breaker = global_error_handler.get_breaker(breaker_name)
            
            if not breaker.is_available():
                raise RuntimeError(
                    f"Service '{breaker_name}' is currently unavailable. "
                    f"Circuit breaker is open."
                )
            
            try:
                result = func(*args, **kwargs)
                breaker.record_success()
                return result
            except Exception as e:
                breaker.record_failure(e)
                raise
        
        return wrapper
    return decorator


# Global instance
_global_error_handler: Optional[ErrorHandler] = None


def get_error_handler(log_dir: str = None) -> ErrorHandler:
    """Get global error handler instance."""
    global _global_error_handler
    if _global_error_handler is None:
        _global_error_handler = ErrorHandler(log_dir)
    return _global_error_handler


# Fallback mechanisms
class FallbackHandler:
    """Handler for fallback mechanisms."""
    
    def __init__(self):
        self.fallbacks: Dict[str, Callable] = {}
    
    def register_fallback(self, service: str, fallback_fn: Callable):
        """Register a fallback function."""
        self.fallbacks[service] = fallback_fn
    
    def execute_with_fallback(self, service: str, primary_fn: Callable, 
                          *args, **kwargs) -> Any:
        """Execute with fallback if primary fails."""
        try:
            return primary_fn(*args, **kwargs)
        except Exception as e:
            logger.warning(f"Primary service '{service}' failed: {e}")
            
            if service in self.fallbacks:
                logger.info(f"Using fallback for '{service}'")
                return self.fallbacks[service](*args, **kwargs)
            
            raise


# Global fallback handler
_global_fallback_handler: Optional[FallbackHandler] = None


def get_fallback_handler() -> FallbackHandler:
    """Get global fallback handler."""
    global _global_fallback_handler
    if _global_fallback_handler is None:
        _global_fallback_handler = FallbackHandler()
    return _global_fallback_handler


if __name__ == '__main__':
    # Test the error handler
    handler = get_error_handler('./error_logs')
    
    breaker = handler.get_breaker('test_service')
    
    # Test circuit breaker
    for i in range(7):
        print(f"Attempt {i+1}: available = {breaker.is_available()}")
        if i < 3:
            breaker.record_failure(Exception("Test error"))
        else:
            breaker.record_success()
    
    # Test summary
    summary = handler.get_error_summary()
    print(f"Error summary: {summary}")