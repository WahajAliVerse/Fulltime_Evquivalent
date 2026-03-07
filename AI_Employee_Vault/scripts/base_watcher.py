"""
base_watcher.py - Template for all watcher scripts

This module provides the base class for all watcher implementations.
Watchers are lightweight Python scripts that run continuously, monitoring
various inputs and creating actionable files for Claude to process.

All watchers follow the same pattern:
1. Initialize with vault path and check interval
2. Continuously poll for new items
3. Create .md action files in the Needs_Action folder
4. Log all activity
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
import json


class BaseWatcher(ABC):
    """Abstract base class for all watcher implementations"""
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.logs_dir = self.vault_path / 'Logs'
        self.check_interval = check_interval
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = self._setup_logging()
        
        # Track processed items to avoid duplicates
        self.processed_ids = set()
        
        # Load previously processed IDs from cache
        self._load_processed_cache()
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging to file and console"""
        logger = logging.getLogger(self.__class__.__name__)
        logger.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler
        log_file = self.logs_dir / f'watcher_{datetime.now().strftime("%Y-%m-%d")}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Add handlers
        if not logger.handlers:
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
        
        return logger
    
    def _load_processed_cache(self):
        """Load previously processed item IDs from cache file"""
        cache_file = self.vault_path / '.processed_cache.json'
        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    self.processed_ids = set(data.get('ids', []))
                    self.logger.info(f'Loaded {len(self.processed_ids)} processed IDs from cache')
            except Exception as e:
                self.logger.warning(f'Could not load processed cache: {e}')
                self.processed_ids = set()
        else:
            self.processed_ids = set()
    
    def _save_processed_cache(self):
        """Save processed item IDs to cache file"""
        cache_file = self.vault_path / '.processed_cache.json'
        try:
            with open(cache_file, 'w') as f:
                json.dump({
                    'ids': list(self.processed_ids),
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
        except Exception as e:
            self.logger.warning(f'Could not save processed cache: {e}')
    
    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items to process.
        
        Returns:
            List of new items (each item should be a dict with relevant data)
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create a .md action file in the Needs_Action folder.
        
        Args:
            item: The item to create an action file for
            
        Returns:
            Path to the created file
        """
        pass
    
    def _create_metadata_file(self, action_file: Path, metadata: dict):
        """Create a companion metadata JSON file"""
        meta_file = action_file.with_suffix('.meta.json')
        metadata['created_at'] = datetime.now().isoformat()
        metadata['watcher'] = self.__class__.__name__
        
        with open(meta_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        return meta_file
    
    def run(self):
        """
        Main run loop. Continuously checks for updates and processes them.
        
        This method runs indefinitely until interrupted (Ctrl+C).
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        
        try:
            while True:
                try:
                    # Check for new items
                    items = self.check_for_updates()
                    
                    if items:
                        self.logger.info(f'Found {len(items)} new item(s) to process')
                        
                        for item in items:
                            try:
                                action_file = self.create_action_file(item)
                                self.logger.info(f'Created action file: {action_file.name}')
                            except Exception as e:
                                self.logger.error(f'Error creating action file: {e}')
                    
                    # Save cache periodically
                    self._save_processed_cache()
                    
                except Exception as e:
                    self.logger.error(f'Error in check loop: {e}')
                
                # Wait before next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
            self._save_processed_cache()
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            self._save_processed_cache()
            raise
