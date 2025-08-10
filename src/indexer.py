"""
Image Indexer Module

Manages creation and manipulation of image indexes.
Provides functionality to create, update, and query image indexes.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ImageIndex:
    """
    Represents an index of images in a directory.
    
    Stores metadata about all images found in a scanned directory,
    including timestamps, paths, and image details.
    """
    
    def __init__(self, source_path: str):
        """
        Initialize an ImageIndex.
        
        Args:
            source_path: The root path that was scanned
        """
        self.source_path = source_path
        self.scan_timestamp = datetime.now().isoformat()
        self.images: List[Dict[str, Any]] = []
        self.total_images = 0
        
    def add_image(self, image_metadata: Dict[str, Any]) -> None:
        """
        Add an image to the index.
        
        Args:
            image_metadata: Dictionary containing image metadata
        """
        self.images.append(image_metadata)
        self.total_images = len(self.images)
    
    def remove_image(self, file_path: str) -> bool:
        """
        Remove an image from the index.
        
        Args:
            file_path: Path of the image to remove
            
        Returns:
            True if image was found and removed, False otherwise
        """
        for i, image in enumerate(self.images):
            if image['absolute_path'] == file_path:
                self.images.pop(i)
                self.total_images = len(self.images)
                return True
        return False
    
    def find_image_by_hash(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """
        Find an image in the index by its hash.
        
        Args:
            file_hash: SHA256 hash of the image
            
        Returns:
            Image metadata if found, None otherwise
        """
        for image in self.images:
            if image['file_hash'] == file_hash:
                return image
        return None
    
    def find_images_by_filename(self, filename: str) -> List[Dict[str, Any]]:
        """
        Find images in the index by filename.
        
        Args:
            filename: Name of the file to search for
            
        Returns:
            List of matching image metadata dictionaries
        """
        matching_images = []
        for image in self.images:
            if image['filename'] == filename:
                matching_images.append(image)
        return matching_images
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the index to a dictionary for serialization.
        
        Returns:
            Dictionary representation of the index
        """
        return {
            'source_path': self.source_path,
            'scan_timestamp': self.scan_timestamp,
            'total_images': self.total_images,
            'images': self.images
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ImageIndex':
        """
        Create an ImageIndex from a dictionary.
        
        Args:
            data: Dictionary containing index data
            
        Returns:
            ImageIndex instance
        """
        # Create instance with source path
        instance = cls(data['source_path'])
        
        # Set attributes from data
        instance.scan_timestamp = data['scan_timestamp']
        instance.total_images = data['total_images']
        instance.images = data['images']
        
        return instance
    
    def update_statistics(self) -> None:
        """
        Update index statistics like total_images count.
        """
        self.total_images = len(self.images)