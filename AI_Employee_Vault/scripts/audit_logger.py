#!/usr/bin/env python3
"""
audit_logger.py - Comprehensive Audit Logging System

This module provides comprehensive audit logging for all AI Employee actions.

Features:
- Structured JSON logging
- Action categorization
- User attribution
- Search and filtering
- Retention policies
- Compliance reporting

Usage:
    from audit_logger import AuditLogger
    
    logger = AuditLogger(vault_path)
    logger.log_action('email_send', {'to': 'client@example.com'}, user='ai')
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from enum import Enum


class ActionType(Enum):
    """Types of actions that can be logged"""
    # Communication
    EMAIL_SEND = "email_send"
    EMAIL_DRAFT = "email_draft"
    EMAIL_READ = "email_read"
    WHATSAPP_SEND = "whatsapp_send"
    WHATSAPP_READ = "whatsapp_read"
    LINKEDIN_POST = "linkedin_post"
    FACEBOOK_POST = "facebook_post"
    INSTAGRAM_POST = "instagram_post"
    TWITTER_TWEET = "twitter_tweet"
    
    # Financial
    INVOICE_CREATE = "invoice_create"
    INVOICE_SEND = "invoice_send"
    PAYMENT_CREATE = "payment_create"
    PAYMENT_SEND = "payment_send"
    TRANSACTION_LOG = "transaction_log"
    
    # File Operations
    FILE_CREATE = "file_create"
    FILE_READ = "file_read"
    FILE_UPDATE = "file_update"
    FILE_DELETE = "file_delete"
    FILE_MOVE = "file_move"
    
    # Workflow
    APPROVAL_REQUEST = "approval_request"
    APPROVAL_GRANT = "approval_grant"
    APPROVAL_REJECT = "approval_reject"
    TASK_CREATE = "task_create"
    TASK_COMPLETE = "task_complete"
    
    # System
    WATCHER_TRIGGER = "watcher_trigger"
    ORCHESTRATOR_RUN = "orchestrator_run"
    BRIEFING_GENERATE = "briefing_generate"
    SYSTEM_ERROR = "system_error"
    SYSTEM_RECOVERY = "system_recovery"
    
    # External API
    ODOO_ACTION = "odoo_action"
    API_CALL = "api_call"


class AuditLogger:
    """
    Comprehensive audit logger for AI Employee.
    
    All logs are stored in structured JSON format with:
    - Timestamp
    - Action type
    - Actor (who performed the action)
    - Parameters
    - Result
    - Metadata
    """
    
    def __init__(self, vault_path: str, retention_days: int = 90):
        self.vault_path = Path(vault_path)
        self.logs_folder = self.vault_path / 'Logs' / 'Audit'
        self.retention_days = retention_days
        
        # Ensure folder exists
        self.logs_folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Daily log cache
        self._current_date = None
        self._current_log = []
    
    def _setup_logging(self):
        """Setup Python logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.logs_folder / 'audit.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('AuditLogger')
    
    def _get_log_file(self) -> Path:
        """Get today's log file path"""
        today = datetime.now().strftime('%Y-%m-%d')
        return self.logs_folder / f'audit_{today}.json'
    
    def _load_today_log(self) -> List[dict]:
        """Load today's log entries"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        if self._current_date != today:
            self._current_date = today
            log_file = self._get_log_file()
            
            if log_file.exists():
                try:
                    with open(log_file, 'r') as f:
                        self._current_log = json.load(f)
                except:
                    self._current_log = []
            else:
                self._current_log = []
        
        return self._current_log
    
    def _save_log(self):
        """Save current log to file"""
        log_file = self._get_log_file()
        
        with open(log_file, 'w') as f:
            json.dump(self._current_log, f, indent=2, default=str)
    
    def log_action(self, action_type: str, parameters: Dict[str, Any],
                   actor: str = 'ai', result: str = 'success',
                   metadata: Dict[str, Any] = None) -> str:
        """
        Log an action.
        
        Args:
            action_type: Type of action (see ActionType)
            parameters: Action parameters
            actor: Who performed the action (ai, human, system)
            result: Result of the action (success, failure, pending)
            metadata: Additional metadata
            
        Returns:
            Log entry ID
        """
        entry = {
            'id': self._generate_entry_id(),
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': actor,
            'parameters': self._sanitize_parameters(parameters),
            'result': result,
            'metadata': metadata or {}
        }
        
        # Load current log and append
        log = self._load_today_log()
        log.append(entry)
        self._current_log = log
        
        # Save
        self._save_log()
        
        # Also log to Python logging
        self.logger.info(
            f"Action: {action_type}, Actor: {actor}, Result: {result}"
        )
        
        return entry['id']
    
    def _generate_entry_id(self) -> str:
        """Generate unique entry ID"""
        import uuid
        return str(uuid.uuid4())[:8]
    
    def _sanitize_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize parameters (remove sensitive data)"""
        sanitized = {}
        
        sensitive_keys = [
            'password', 'secret', 'token', 'api_key', 'apikey',
            'credential', 'private_key', 'access_token'
        ]
        
        for key, value in parameters.items():
            if any(s in key.lower() for s in sensitive_keys):
                sanitized[key] = '[REDACTED]'
            else:
                sanitized[key] = value
        
        return sanitized
    
    def search_logs(self, action_type: str = None, actor: str = None,
                   result: str = None, start_date: datetime = None,
                   end_date: datetime = None, search_text: str = None,
                   limit: int = 100) -> List[dict]:
        """
        Search audit logs.
        
        Args:
            action_type: Filter by action type
            actor: Filter by actor
            result: Filter by result
            start_date: Start of date range
            end_date: End of date range
            search_text: Full-text search
            limit: Maximum results
            
        Returns:
            List of matching log entries
        """
        results = []
        
        # Determine date range to search
        if start_date is None:
            start_date = datetime.now() - timedelta(days=30)
        
        if end_date is None:
            end_date = datetime.now()
        
        # Search each day's log
        current_date = start_date
        while current_date <= end_date and len(results) < limit:
            log_file = self.logs_folder / f'audit_{current_date.strftime("%Y-%m-%d")}.json'
            
            if log_file.exists():
                try:
                    with open(log_file, 'r') as f:
                        log = json.load(f)
                    
                    for entry in log:
                        if self._matches_filter(entry, action_type, actor, result, search_text):
                            results.append(entry)
                            
                            if len(results) >= limit:
                                break
                except:
                    pass
            
            current_date += timedelta(days=1)
        
        return results
    
    def _matches_filter(self, entry: dict, action_type: str, actor: str,
                       result: str, search_text: str) -> bool:
        """Check if entry matches filters"""
        if action_type and entry.get('action_type') != action_type:
            return False
        
        if actor and entry.get('actor') != actor:
            return False
        
        if result and entry.get('result') != result:
            return False
        
        if search_text:
            search_lower = search_text.lower()
            
            # Search in action type
            if search_lower in entry.get('action_type', '').lower():
                return True
            
            # Search in parameters
            params_str = json.dumps(entry.get('parameters', {})).lower()
            if search_lower in params_str:
                return True
            
            # Search in metadata
            meta_str = json.dumps(entry.get('metadata', {})).lower()
            if search_lower in meta_str:
                return True
            
            return False
        
        return True
    
    def get_action_summary(self, start_date: datetime = None,
                          end_date: datetime = None) -> Dict[str, Any]:
        """
        Get summary of actions in date range.
        
        Returns:
            Summary statistics
        """
        if start_date is None:
            start_date = datetime.now() - timedelta(days=7)
        
        if end_date is None:
            end_date = datetime.now()
        
        logs = self.search_logs(
            start_date=start_date,
            end_date=end_date,
            limit=10000
        )
        
        summary = {
            'total_actions': len(logs),
            'by_type': {},
            'by_actor': {},
            'by_result': {},
            'by_day': {},
            'errors': 0
        }
        
        for entry in logs:
            # By type
            action_type = entry.get('action_type', 'unknown')
            summary['by_type'][action_type] = summary['by_type'].get(action_type, 0) + 1
            
            # By actor
            actor = entry.get('actor', 'unknown')
            summary['by_actor'][actor] = summary['by_actor'].get(actor, 0) + 1
            
            # By result
            result = entry.get('result', 'unknown')
            summary['by_result'][result] = summary['by_result'].get(result, 0) + 1
            
            if result == 'failure' or result == 'error':
                summary['errors'] += 1
            
            # By day
            date = entry.get('timestamp', '')[:10]
            summary['by_day'][date] = summary['by_day'].get(date, 0) + 1
        
        return summary
    
    def get_compliance_report(self, period: str = 'weekly') -> Dict[str, Any]:
        """
        Generate compliance report.
        
        Args:
            period: 'daily', 'weekly', 'monthly'
            
        Returns:
            Compliance report
        """
        if period == 'daily':
            days = 1
        elif period == 'weekly':
            days = 7
        else:
            days = 30
        
        start_date = datetime.now() - timedelta(days=days)
        summary = self.get_action_summary(start_date=start_date)
        
        report = {
            'period': period,
            'generated_at': datetime.now().isoformat(),
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': datetime.now().strftime('%Y-%m-%d'),
            'total_actions': summary['total_actions'],
            'error_rate': summary['errors'] / summary['total_actions'] * 100 if summary['total_actions'] > 0 else 0,
            'top_actions': sorted(summary['by_type'].items(), key=lambda x: -x[1])[:5],
            'actor_breakdown': summary['by_actor'],
            'success_rate': summary['by_result'].get('success', 0) / summary['total_actions'] * 100 if summary['total_actions'] > 0 else 0
        }
        
        return report
    
    def cleanup_old_logs(self):
        """Remove logs older than retention period"""
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        for log_file in self.logs_folder.glob('audit_*.json'):
            try:
                # Extract date from filename
                date_str = log_file.stem.replace('audit_', '')
                file_date = datetime.strptime(date_str, '%Y-%m-%d')
                
                if file_date < cutoff_date:
                    log_file.unlink()
                    self.logger.info(f"Deleted old log: {log_file}")
            except Exception as e:
                self.logger.error(f"Error cleaning up {log_file}: {e}")
    
    def export_logs(self, output_path: str, start_date: datetime = None,
                   end_date: datetime = None, format: str = 'json'):
        """
        Export logs to file.
        
        Args:
            output_path: Output file path
            start_date: Start of date range
            end_date: End of date range
            format: 'json' or 'csv'
        """
        logs = self.search_logs(
            start_date=start_date,
            end_date=end_date,
            limit=100000
        )
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        if format == 'json':
            with open(output_file, 'w') as f:
                json.dump(logs, f, indent=2, default=str)
        elif format == 'csv':
            import csv
            
            if logs:
                keys = logs[0].keys()
                with open(output_file, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(logs)


# Global audit logger instance
_audit_logger: Optional[AuditLogger] = None


def get_audit_logger(vault_path: str = None) -> AuditLogger:
    """Get or create global audit logger"""
    global _audit_logger
    
    if _audit_logger is None:
        if vault_path is None:
            vault_path = Path(__file__).parent.parent
        _audit_logger = AuditLogger(vault_path)
    
    return _audit_logger


# Convenience functions

def log_action(action_type: str, parameters: Dict[str, Any],
               actor: str = 'ai', result: str = 'success',
               vault_path: str = None):
    """Log an action using global logger"""
    logger = get_audit_logger(vault_path)
    return logger.log_action(action_type, parameters, actor, result)
