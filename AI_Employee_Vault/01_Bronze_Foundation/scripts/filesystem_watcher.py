"""
filesystem_watcher.py - Monitor a drop folder for new files

This watcher monitors a designated "drop folder" for new files.
When a file is added, it creates an action file in Needs_Action
for Claude to process.

Usage:
    python filesystem_watcher.py /path/to/vault /path/to/drop_folder

Or with defaults:
    python filesystem_watcher.py
"""

import sys
import shutil
import hashlib
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher

# For file system monitoring
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
except ImportError:
    WATCHDOG_AVAILABLE = False
    print("Note: watchdog not installed. Using polling mode instead.")
    print("Install with: pip install watchdog")


class DropFolderHandler(FileSystemEventHandler):
    """Handle file system events for the drop folder"""
    
    def __init__(self, watcher):
        self.watcher = watcher
        self.logger = watcher.logger
    
    def on_created(self, event):
        """Handle file creation events"""
        if event.is_directory:
            return
        
        source = Path(event.src_path)
        self.logger.info(f'New file detected: {source.name}')
        
        # Process the file
        self.watcher.process_new_file(source)
    
    def on_moved(self, event):
        """Handle file move events (files moved into drop folder)"""
        if event.is_directory:
            return
        
        dest = Path(event.dest_path)
        self.logger.info(f'File moved into drop folder: {dest.name}')
        
        # Process the file
        self.watcher.process_new_file(dest)


class FilesystemWatcher(BaseWatcher):
    """Watcher for monitoring a drop folder for new files"""
    
    def __init__(self, vault_path: str, drop_folder_path: str = None, check_interval: int = 30):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            drop_folder_path: Path to the drop folder (default: vault/Drop)
            check_interval: Seconds between checks (default: 30)
        """
        super().__init__(vault_path, check_interval)
        
        # Setup drop folder
        if drop_folder_path:
            self.drop_folder = Path(drop_folder_path)
        else:
            self.drop_folder = self.vault_path / 'Drop'
        
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track file hashes to detect changes
        self.file_hashes = {}
        self._load_file_hashes()
    
    def _load_file_hashes(self):
        """Load previously seen file hashes"""
        hash_file = self.vault_path / '.file_hashes.json'
        if hash_file.exists():
            try:
                import json
                with open(hash_file, 'r') as f:
                    self.file_hashes = json.load(f)
                self.logger.info(f'Loaded {len(self.file_hashes)} file hashes')
            except Exception as e:
                self.logger.warning(f'Could not load file hashes: {e}')
                self.file_hashes = {}
        else:
            self.file_hashes = {}
    
    def _save_file_hashes(self):
        """Save file hashes to disk"""
        hash_file = self.vault_path / '.file_hashes.json'
        try:
            import json
            with open(hash_file, 'w') as f:
                json.dump(self.file_hashes, f, indent=2)
        except Exception as e:
            self.logger.warning(f'Could not save file hashes: {e}')
    
    def _calculate_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of a file"""
        hash_md5 = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def process_new_file(self, file_path: Path):
        """
        Process a newly detected file.
        
        Args:
            file_path: Path to the new file
        """
        try:
            # Calculate hash
            file_hash = self._calculate_hash(file_path)
            
            # Check if we've seen this file before
            if file_hash in self.file_hashes:
                self.logger.debug(f'File already processed: {file_path.name}')
                return
            
            # Create action file
            self.create_action_file({
                'file_path': str(file_path),
                'file_name': file_path.name,
                'file_size': file_path.stat().st_size,
                'file_hash': file_hash
            })
            
            # Mark as processed
            self.file_hashes[file_hash] = {
                'original_name': file_path.name,
                'processed_at': datetime.now().isoformat()
            }
            self._save_file_hashes()
            
            # Add to processed IDs
            self.processed_ids.add(file_path.name)
            
        except Exception as e:
            self.logger.error(f'Error processing file {file_path.name}: {e}')
    
    def check_for_updates(self) -> list:
        """
        Check for new files in the drop folder.
        
        Returns:
            List of new file information dicts
        """
        new_files = []
        
        try:
            # Scan drop folder
            for file_path in self.drop_folder.iterdir():
                if file_path.is_file() and not file_path.name.startswith('.'):
                    # Check if already processed
                    if file_path.name not in self.processed_ids:
                        file_hash = self._calculate_hash(file_path)
                        
                        if file_hash not in self.file_hashes:
                            new_files.append({
                                'file_path': str(file_path),
                                'file_name': file_path.name,
                                'file_size': file_path.stat().st_size,
                                'file_hash': file_hash
                            })
        except Exception as e:
            self.logger.error(f'Error scanning drop folder: {e}')
        
        return new_files
    
    def create_action_file(self, item) -> Path:
        """
        Create a .md action file for the new file drop.
        
        Args:
            item: Dict with file information
            
        Returns:
            Path to the created action file
        """
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = item['file_name'].replace(' ', '_')
        filename = f'FILE_DROP_{timestamp}_{safe_name}.md'
        
        filepath = self.needs_action / filename
        
        # Create content
        content = f'''---
type: file_drop
original_name: {item['file_name']}
file_path: {item['file_path']}
file_size: {item['file_size']} bytes
file_hash: {item['file_hash']}
received: {datetime.now().isoformat()}
priority: normal
status: pending
---

# 📁 New File Drop

## File Information
- **Original Name**: {item['file_name']}
- **Size**: {item['file_size']} bytes
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Location**: `{item['file_path']}`

## File Content Preview
<!-- AI Employee: Read the file and provide a summary here -->

## Suggested Actions
- [ ] Review file content
- [ ] Categorize file type
- [ ] Take appropriate action
- [ ] Move original file to archive or delete
- [ ] Mark this task as complete

## Notes
<!-- Add any relevant notes or context here -->

---
*Automatically created by Filesystem Watcher*
'''
        
        # Write file
        filepath.write_text(content)
        
        # Create metadata file
        self._create_metadata_file(filepath, {
            'type': 'file_drop',
            'original_name': item['file_name'],
            'file_path': item['file_path'],
            'file_size': item['file_size'],
            'file_hash': item['file_hash']
        })
        
        return filepath
    
    def run_with_watchdog(self):
        """Run using watchdog for real-time file monitoring"""
        if not WATCHDOG_AVAILABLE:
            self.logger.warning('Watchdog not available, falling back to polling mode')
            return self.run()
        
        self.logger.info(f'Starting {self.__class__.__name__} with watchdog')
        self.logger.info(f'Drop folder: {self.drop_folder}')
        
        try:
            # Setup watchdog observer
            event_handler = DropFolderHandler(self)
            observer = Observer()
            observer.schedule(event_handler, str(self.drop_folder), recursive=False)
            observer.start()
            
            self.logger.info('Watchdog observer started. Press Ctrl+C to stop.')
            
            # Keep running
            while True:
                time.sleep(1)
                
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
            observer.stop()
            self._save_file_hashes()
        except Exception as e:
            self.logger.error(f'Error in watchdog: {e}')
            observer.stop()
            self._save_file_hashes()
            raise
        finally:
            observer.join()


def main():
    """Main entry point"""
    # Parse arguments
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default: look for vault in same directory
        vault_path = str(Path(__file__).parent)
    
    if len(sys.argv) > 2:
        drop_folder = sys.argv[2]
    else:
        drop_folder = None
    
    # Create and run watcher
    watcher = FilesystemWatcher(vault_path, drop_folder)
    
    # Try watchdog mode first, fall back to polling
    if WATCHDOG_AVAILABLE:
        watcher.run_with_watchdog()
    else:
        watcher.run()


if __name__ == '__main__':
    main()
