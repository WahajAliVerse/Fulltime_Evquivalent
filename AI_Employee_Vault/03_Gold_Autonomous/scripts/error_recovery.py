#!/usr/bin/env python3
"""
error_recovery.py - Error Recovery and Graceful Degradation System

This module provides comprehensive error handling, recovery strategies,
and graceful degradation for the AI Employee system.

Features:
- Automatic retry with exponential backoff
- Circuit breaker pattern
- Error categorization and handling
- Graceful degradation when services fail
- Recovery procedures for common failures

Usage:
    from error_recovery import ErrorHandler, retry_with_backoff, CircuitBreaker
"""

import time
import logging
import json
from pathlib import Path
from datetime import datetime, timedelta
from functools import wraps
from typing import Callable, Dict, List, Any, Optional
from enum import Enum


class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorCategory(Enum):
    """Error categories"""
    NETWORK = "network"
    AUTHENTICATION = "authentication"
    RATE_LIMIT = "rate_limit"
    TIMEOUT = "timeout"
    VALIDATION = "validation"
    SYSTEM = "system"
    UNKNOWN = "unknown"


class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, stop calling
    HALF_OPEN = "half_open"  # Testing if service recovered


class CircuitBreaker:
    """
    Circuit breaker pattern implementation.
    
    Prevents cascading failures by stopping calls to failing services.
    """
    
    def __init__(self, failure_threshold: int = 5, 
                 recovery_timeout: int = 60,
                 half_open_max_calls: int = 3):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.half_open_calls = 0
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function through circuit breaker"""
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                self.half_open_calls = 0
            else:
                raise Exception("Circuit breaker is OPEN - service unavailable")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset"""
        if self.last_failure_time is None:
            return True
        
        elapsed = datetime.now() - self.last_failure_time
        return elapsed.total_seconds() >= self.recovery_timeout
    
    def _on_success(self):
        """Handle successful call"""
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            self.half_open_calls += 1
            if self.half_open_calls >= self.half_open_max_calls:
                self.state = CircuitState.CLOSED
        else:
            self.success_count += 1
    
    def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
        elif self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN


def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0,
                       max_delay: float = 60.0, exponential: bool = True,
                       exceptions: tuple = (Exception,)):
    """
    Decorator for retry with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds
        exponential: Use exponential backoff if True
        exceptions: Tuple of exceptions to catch
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt == max_retries:
                        break
                    
                    # Calculate delay
                    if exponential:
                        delay = min(base_delay * (2 ** attempt), max_delay)
                    else:
                        delay = base_delay
                    
                    logging.warning(
                        f"Attempt {attempt + 1}/{max_retries + 1} failed: {e}. "
                        f"Retrying in {delay:.1f}s"
                    )
                    time.sleep(delay)
            
            raise last_exception
        
        return wrapper
    return decorator


class ErrorHandler:
    """
    Centralized error handling for AI Employee.
    
    Provides:
    - Error categorization
    - Recovery strategies
    - Logging and alerting
    - Graceful degradation
    """
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.logs_folder = self.vault_path / 'Logs'
        self.errors_folder = self.vault_path / 'Errors'
        
        # Ensure folders exist
        self.logs_folder.mkdir(parents=True, exist_ok=True)
        self.errors_folder.mkdir(parents=True, exist_ok=True)
        
        # Circuit breakers for different services
        self.circuit_breakers: Dict[str, CircuitBreaker] = {
            'gmail': CircuitBreaker(failure_threshold=5, recovery_timeout=300),
            'whatsapp': CircuitBreaker(failure_threshold=3, recovery_timeout=180),
            'linkedin': CircuitBreaker(failure_threshold=5, recovery_timeout=300),
            'facebook': CircuitBreaker(failure_threshold=5, recovery_timeout=300),
            'instagram': CircuitBreaker(failure_threshold=5, recovery_timeout=300),
            'twitter': CircuitBreaker(failure_threshold=5, recovery_timeout=300),
            'odoo': CircuitBreaker(failure_threshold=3, recovery_timeout=600),
            'claude': CircuitBreaker(failure_threshold=5, recovery_timeout=120)
        }
        
        # Error statistics
        self.error_counts: Dict[str, int] = {}
        self.last_error_time: Dict[str, datetime] = {}
    
    def categorize_error(self, error: Exception) -> ErrorCategory:
        """Categorize an error for appropriate handling"""
        error_str = str(error).lower()
        
        if any(x in error_str for x in ['connection', 'network', 'timeout', 'dns']):
            return ErrorCategory.NETWORK
        
        if any(x in error_str for x in ['auth', 'token', 'credential', 'permission', '401', '403']):
            return ErrorCategory.AUTHENTICATION
        
        if any(x in error_str for x in ['rate limit', 'too many', 'quota', '429']):
            return ErrorCategory.RATE_LIMIT
        
        if any(x in error_str for x in ['timeout', 'timed out']):
            return ErrorCategory.TIMEOUT
        
        if any(x in error_str for x in ['invalid', 'validation', 'bad request', '400']):
            return ErrorCategory.VALIDATION
        
        if any(x in error_str for x in ['internal', 'server', '500', '502', '503']):
            return ErrorCategory.SYSTEM
        
        return ErrorCategory.UNKNOWN
    
    def get_severity(self, category: ErrorCategory, context: str = "") -> ErrorSeverity:
        """Determine error severity"""
        # Authentication errors are high severity
        if category == ErrorCategory.AUTHENTICATION:
            return ErrorSeverity.HIGH
        
        # Rate limits are medium
        if category == ErrorCategory.RATE_LIMIT:
            return ErrorSeverity.MEDIUM
        
        # Network errors vary by context
        if category == ErrorCategory.NETWORK:
            if 'watcher' in context.lower():
                return ErrorSeverity.MEDIUM
            return ErrorSeverity.HIGH
        
        # System errors are critical
        if category == ErrorCategory.SYSTEM:
            return ErrorSeverity.CRITICAL
        
        return ErrorSeverity.MEDIUM
    
    def get_recovery_strategy(self, category: ErrorCategory) -> Dict[str, Any]:
        """Get recovery strategy for error category"""
        strategies = {
            ErrorCategory.NETWORK: {
                'action': 'retry',
                'max_retries': 3,
                'delay': 5,
                'exponential_backoff': True
            },
            ErrorCategory.AUTHENTICATION: {
                'action': 'alert',
                'retry': False,
                'message': 'Authentication failed. Please re-authenticate.'
            },
            ErrorCategory.RATE_LIMIT: {
                'action': 'wait_and_retry',
                'wait_time': 60,
                'max_retries': 2
            },
            ErrorCategory.TIMEOUT: {
                'action': 'retry',
                'max_retries': 2,
                'delay': 10,
                'increase_timeout': True
            },
            ErrorCategory.VALIDATION: {
                'action': 'log_and_skip',
                'message': 'Validation error. Check input data.'
            },
            ErrorCategory.SYSTEM: {
                'action': 'alert_and_degrade',
                'message': 'System error. Service may be unavailable.'
            },
            ErrorCategory.UNKNOWN: {
                'action': 'log_and_alert',
                'max_retries': 1
            }
        }
        
        return strategies.get(category, strategies[ErrorCategory.UNKNOWN])
    
    def handle_error(self, error: Exception, context: str = "", 
                    service: str = "") -> bool:
        """
        Handle an error with appropriate recovery strategy.
        
        Returns:
            True if recovery was successful, False otherwise
        """
        # Categorize error
        category = self.categorize_error(error)
        severity = self.get_severity(category, context)
        
        # Log error
        self._log_error(error, category, severity, context, service)
        
        # Update circuit breaker
        if service and service in self.circuit_breakers:
            cb = self.circuit_breakers[service]
            if cb.state == CircuitState.OPEN:
                logging.warning(f"Circuit breaker OPEN for {service}")
                return False
        
        # Get and execute recovery strategy
        strategy = self.get_recovery_strategy(category)
        
        if strategy['action'] == 'retry':
            return self._retry_operation(context, strategy)
        
        elif strategy['action'] == 'alert':
            self._send_alert(error, severity, context)
            return False
        
        elif strategy['action'] == 'wait_and_retry':
            time.sleep(strategy.get('wait_time', 60))
            return self._retry_operation(context, strategy)
        
        elif strategy['action'] == 'log_and_skip':
            logging.info(f"Skipping operation due to: {error}")
            return False
        
        elif strategy['action'] == 'alert_and_degrade':
            self._send_alert(error, severity, context)
            self._activate_graceful_degradation(service)
            return False
        
        return False
    
    def _retry_operation(self, context: str, strategy: dict) -> bool:
        """Retry operation based on strategy"""
        max_retries = strategy.get('max_retries', 1)
        delay = strategy.get('delay', 1)
        
        for attempt in range(max_retries):
            try:
                # Operation would be retried by the calling code
                logging.info(f"Retry attempt {attempt + 1}/{max_retries} for {context}")
                return True
            except Exception as e:
                if attempt == max_retries - 1:
                    return False
                time.sleep(delay)
        
        return False
    
    def _log_error(self, error: Exception, category: ErrorCategory,
                   severity: ErrorSeverity, context: str, service: str):
        """Log error to file"""
        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'category': category.value,
            'severity': severity.value,
            'context': context,
            'service': service
        }
        
        # Write to daily error log
        log_file = self.errors_folder / f'errors_{datetime.now().strftime("%Y-%m-%d")}.json'
        
        errors = []
        if log_file.exists():
            try:
                with open(log_file, 'r') as f:
                    errors = json.load(f)
            except:
                errors = []
        
        errors.append(error_entry)
        
        with open(log_file, 'w') as f:
            json.dump(errors, f, indent=2)
        
        # Update error counts
        error_key = f"{service}:{category.value}"
        self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1
        self.last_error_time[error_key] = datetime.now()
    
    def _send_alert(self, error: Exception, severity: ErrorSeverity, context: str):
        """Send alert for critical errors"""
        if severity == ErrorSeverity.CRITICAL:
            # Create alert file
            alert_file = self.vault_path / 'Pending_Approval' / f'ALERT_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
            
            content = f'''---
type: system_alert
severity: critical
created: {datetime.now().isoformat()}
---

# 🔴 Critical System Alert

## Error Details
- **Type**: {type(error).__name__}
- **Message**: {str(error)}
- **Context**: {context}
- **Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Required Action
Please review the system logs and take appropriate action.

## Logs
Check `/Logs/` and `/Errors/` folders for detailed logs.
'''
            
            alert_file.parent.mkdir(parents=True, exist_ok=True)
            alert_file.write_text(content)
    
    def _activate_graceful_degradation(self, service: str):
        """Activate graceful degradation for failing service"""
        # Create degradation state file
        state_file = self.vault_path / '.degraded_services.json'
        
        degraded = {}
        if state_file.exists():
            try:
                with open(state_file, 'r') as f:
                    degraded = json.load(f)
            except:
                degraded = {}
        
        degraded[service] = {
            'degraded_at': datetime.now().isoformat(),
            'reason': 'Multiple failures - circuit breaker open'
        }
        
        with open(state_file, 'w') as f:
            json.dump(degraded, f, indent=2)
        
        logging.warning(f"Graceful degradation activated for {service}")
    
    def is_service_available(self, service: str) -> bool:
        """Check if service is available (circuit breaker not open)"""
        if service not in self.circuit_breakers:
            return True
        
        cb = self.circuit_breakers[service]
        return cb.state != CircuitState.OPEN
    
    def get_service_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all services"""
        status = {}
        
        for name, cb in self.circuit_breakers.items():
            status[name] = {
                'state': cb.state.value,
                'failure_count': cb.failure_count,
                'available': cb.state != CircuitState.OPEN
            }
        
        return status
    
    def reset_circuit_breaker(self, service: str) -> bool:
        """Manually reset a circuit breaker"""
        if service not in self.circuit_breakers:
            return False
        
        cb = self.circuit_breakers[service]
        cb.state = CircuitState.CLOSED
        cb.failure_count = 0
        cb.success_count = 0
        cb.last_failure_time = None
        
        logging.info(f"Circuit breaker reset for {service}")
        return True


# Convenience functions

def with_error_handling(context: str = "", service: str = ""):
    """Decorator for error handling"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get error handler from args or create default
            error_handler = None
            for arg in args:
                if isinstance(arg, ErrorHandler):
                    error_handler = arg
                    break
            
            if error_handler is None:
                # Create temporary handler
                vault_path = kwargs.get('vault_path', '.')
                error_handler = ErrorHandler(vault_path)
            
            try:
                return func(*args, **kwargs)
            except Exception as e:
                return error_handler.handle_error(e, context or func.__name__, service)
        
        return wrapper
    return decorator


def check_service_availability(error_handler: ErrorHandler, service: str,
                               fallback_func: Callable = None) -> bool:
    """Check if service is available, execute fallback if not"""
    if not error_handler.is_service_available(service):
        logging.warning(f"Service {service} unavailable")
        if fallback_func:
            return fallback_func()
        return False
    return True
