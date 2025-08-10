"""
Image Scanner Module

Handles scanning directories recursively to find all image files.
Supports multiple image formats and provides metadata extraction.
"""

import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
from PIL import Image
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Supported image extensions
SUPPORTED_EXTENSIONS = {
    '.jpg', '.jpeg', '.png', '.gif', '.bmp', 
    '.tiff', '.tif', '.webp', '.ico', '.psd'
}


class ImageScanner:
    """
    Scans directories for image files and extracts metadata.
    
    This class provides functionality to recursively scan directories,
    identify image files, and extract relevant metadata including file
    size, modification time, format, and dimensions.
    """
    
    def __init__(self, supported_extensions: Optional[Set[str]] = None):
        """
        Initialize the ImageScanner.
        
        Args:
            supported_extensions: Set of file extensions to scan for.
                                 If None, uses default supported extensions.
        """
        self.supported_extensions = supported_extensions or SUPPORTED_EXTENSIONS
        self.scanned_files: List[Dict[str, Any]] = []
        
    def scan_directory(self, directory_path: str, recursive: bool = True) -> List[Dict[str, Any]]:
        """
        Scan a directory for image files.
        
        Args:
            directory_path: Path to the directory to scan
            recursive: Whether to scan subdirectories recursively
            
        Returns:
            List of dictionaries containing image metadata
            
        Raises:
            FileNotFoundError: If the directory doesn't exist
            PermissionError: If access to directory is denied
        """
        directory = Path(directory_path)
        
        # Check if directory exists
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        if not directory.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {directory_path}")
        
        # Check directory permissions
        if not os.access(directory, os.R_OK):
            raise PermissionError(f"Permission denied: {directory_path}")
        
        image_files = []
        self.scanned_files = []
        
        try:
            # Choose scanning method based on recursive flag
            if recursive:
                # Use rglob for recursive scanning
                file_pattern = directory.rglob('*')
            else:
                # Use glob for non-recursive scanning
                file_pattern = directory.glob('*')
            
            for file_path in file_pattern:
                if file_path.is_file() and self.is_image_file(file_path):
                    try:
                        # Extract metadata for this image
                        metadata = self.extract_metadata(file_path)
                        
                        # Calculate relative path from the scanned directory
                        relative_path = file_path.relative_to(directory)
                        metadata['relative_path'] = str(relative_path)
                        
                        image_files.append(metadata)
                        logger.debug(f"Found image: {file_path}")
                        
                    except Exception as e:
                        logger.warning(f"Failed to process image {file_path}: {e}")
                        continue
            
            self.scanned_files = image_files
            logger.info(f"Scanned {directory_path}: found {len(image_files)} images")
            return image_files
            
        except PermissionError:
            logger.error(f"Permission denied accessing directory: {directory_path}")
            raise
        except Exception as e:
            logger.error(f"Error scanning directory {directory_path}: {e}")
            raise
    
    def is_image_file(self, file_path: Path) -> bool:
        """
        Check if a file is a supported image format.
        
        Args:
            file_path: Path to the file to check
            
        Returns:
            True if the file is a supported image format
        """
        if not file_path.is_file():
            return False
        
        extension = file_path.suffix.lower()
        return extension in self.supported_extensions
    
    def extract_metadata(self, file_path: Path) -> Dict[str, Any]:
        """
        Extract metadata from an image file.
        
        Args:
            file_path: Path to the image file
            
        Returns:
            Dictionary containing image metadata
            
        Raises:
            PIL.UnidentifiedImageError: If the file is not a valid image
        """
        try:
            # Get basic file information
            stat = file_path.stat()
            
            # Extract image-specific metadata using PIL
            with Image.open(file_path) as img:
                metadata = {
                    'filename': file_path.name,
                    'relative_path': str(file_path),  # Will be updated to relative in scan_directory
                    'absolute_path': str(file_path.absolute()),
                    'size_bytes': stat.st_size,
                    'modified_time': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'file_hash': self.calculate_file_hash(file_path),
                    'format': img.format,
                    'dimensions': [img.width, img.height]
                }
                
            return metadata
            
        except Exception as e:
            logger.error(f"Error extracting metadata from {file_path}: {e}")
            raise
    
    def calculate_file_hash(self, file_path: Path) -> str:
        """
        Calculate SHA256 hash of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            SHA256 hash as hexadecimal string
        """
        hash_sha256 = hashlib.sha256()
        
        try:
            with open(file_path, 'rb') as f:
                # Read file in chunks to handle large files efficiently
                for chunk in iter(lambda: f.read(4096), b''):
                    hash_sha256.update(chunk)
        except (IOError, OSError) as e:
            logger.error(f"Error reading file {file_path}: {e}")
            raise
        
        return hash_sha256.hexdigest()