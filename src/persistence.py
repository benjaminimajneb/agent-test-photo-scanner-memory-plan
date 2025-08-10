"""
Persistence Module

Handles saving and loading of image indexes to/from JSON files.
Provides backup and recovery functionality for data integrity.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging
import shutil

from .indexer import ImageIndex

logger = logging.getLogger(__name__)


class IndexPersistence:
    """
    Manages persistence of image indexes to disk.
    
    Provides functionality to save and load indexes with backup
    and recovery capabilities for data integrity.
    """
    
    def __init__(self, storage_directory: str = "~/.photo_scanner"):
        """
        Initialize IndexPersistence.
        
        Args:
            storage_directory: Directory to store index files
        """
        self.storage_directory = Path(storage_directory).expanduser()
        self.storage_directory.mkdir(parents=True, exist_ok=True)
        
    def save_index(self, index: ImageIndex, index_name: str, create_backup: bool = True) -> bool:
        """
        Save an image index to disk.
        
        Args:
            index: ImageIndex to save
            index_name: Name for the index file
            create_backup: Whether to create a backup of existing file
            
        Returns:
            True if save was successful, False otherwise
        """
        try:
            index_file = self.storage_directory / f"{index_name}.json"
            
            # Create backup if file exists and backup is requested
            if create_backup and index_file.exists():
                self.create_backup(index_file)
            
            # Save the index
            with open(index_file, 'w') as f:
                json.dump(index.to_dict(), f, indent=2)
            
            logger.info(f"Successfully saved index '{index_name}' to {index_file}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save index '{index_name}': {e}")
            return False
    
    def load_index(self, index_name: str) -> Optional[ImageIndex]:
        """
        Load an image index from disk.
        
        Args:
            index_name: Name of the index file to load
            
        Returns:
            ImageIndex if found and valid, None otherwise
        """
        try:
            index_file = self.storage_directory / f"{index_name}.json"
            
            if not index_file.exists():
                logger.warning(f"Index file not found: {index_file}")
                return None
            
            if not self.validate_index_file(index_file):
                logger.error(f"Invalid index file: {index_file}")
                return None
            
            with open(index_file, 'r') as f:
                data = json.load(f)
            
            index = ImageIndex.from_dict(data)
            logger.info(f"Successfully loaded index '{index_name}' from {index_file}")
            return index
            
        except Exception as e:
            logger.error(f"Failed to load index '{index_name}': {e}")
            return None
    
    def list_indexes(self) -> List[str]:
        """
        List all available index files.
        
        Returns:
            List of index names
        """
        try:
            index_files = []
            
            # Find all .json files in storage directory
            for file_path in self.storage_directory.glob("*.json"):
                # Skip backup files
                if "_backup_" not in file_path.name:
                    # Remove .json extension
                    index_name = file_path.stem
                    index_files.append(index_name)
            
            return sorted(index_files)
            
        except Exception as e:
            logger.error(f"Failed to list indexes: {e}")
            return []
    
    def delete_index(self, index_name: str) -> bool:
        """
        Delete an index file.
        
        Args:
            index_name: Name of the index to delete
            
        Returns:
            True if deletion was successful, False otherwise
        """
        try:
            index_file = self.storage_directory / f"{index_name}.json"
            
            if not index_file.exists():
                logger.warning(f"Index file not found for deletion: {index_file}")
                return False
            
            index_file.unlink()
            logger.info(f"Successfully deleted index '{index_name}'")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete index '{index_name}': {e}")
            return False
    
    def create_backup(self, file_path: Path) -> Path:
        """
        Create a backup copy of a file.
        
        Args:
            file_path: Path to the file to backup
            
        Returns:
            Path to the backup file
        """
        try:
            # Create timestamp for backup name
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Create backup filename
            backup_name = f"{file_path.stem}_backup_{timestamp}.json"
            backup_path = file_path.parent / backup_name
            
            # Copy the file
            shutil.copy2(file_path, backup_path)
            
            logger.info(f"Created backup: {backup_path}")
            return backup_path
            
        except Exception as e:
            logger.error(f"Failed to create backup of {file_path}: {e}")
            raise
    
    def restore_from_backup(self, index_name: str) -> bool:
        """
        Restore an index from its backup.
        
        Args:
            index_name: Name of the index to restore
            
        Returns:
            True if restore was successful, False otherwise
        """
        try:
            # Find the most recent backup file
            backup_pattern = f"{index_name}_backup_*.json"
            backup_files = list(self.storage_directory.glob(backup_pattern))
            
            if not backup_files:
                logger.warning(f"No backup files found for index '{index_name}'")
                return False
            
            # Sort by modification time (most recent first)
            backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            latest_backup = backup_files[0]
            
            # Restore from backup
            index_file = self.storage_directory / f"{index_name}.json"
            shutil.copy2(latest_backup, index_file)
            
            logger.info(f"Successfully restored index '{index_name}' from backup {latest_backup}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to restore index '{index_name}' from backup: {e}")
            return False
    
    def validate_index_file(self, file_path: Path) -> bool:
        """
        Validate that an index file is properly formatted.
        
        Args:
            file_path: Path to the index file
            
        Returns:
            True if file is valid, False otherwise
        """
        try:
            if not file_path.exists():
                return False
            
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Check required fields
            required_fields = ['source_path', 'scan_timestamp', 'total_images', 'images']
            
            for field in required_fields:
                if field not in data:
                    logger.warning(f"Missing required field '{field}' in index file {file_path}")
                    return False
            
            # Basic type validation
            if not isinstance(data['images'], list):
                logger.warning(f"Invalid 'images' field type in index file {file_path}")
                return False
            
            if not isinstance(data['total_images'], int):
                logger.warning(f"Invalid 'total_images' field type in index file {file_path}")
                return False
            
            return True
            
        except json.JSONDecodeError as e:
            logger.warning(f"Invalid JSON in index file {file_path}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error validating index file {file_path}: {e}")
            return False