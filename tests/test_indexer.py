"""
Tests for the Image Indexer Module

These tests follow TDD principles - tests are written first,
then implementation follows to make the tests pass.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
from PIL import Image

from src.indexer import ImageIndex


class TestImageIndex:
    """Test cases for ImageIndex class."""
    
    @pytest.fixture
    def sample_metadata(self):
        """Create sample image metadata for testing."""
        return {
            'filename': 'test.jpg',
            'relative_path': 'photos/test.jpg',
            'absolute_path': '/full/path/to/photos/test.jpg',
            'size_bytes': 1024,
            'modified_time': '2024-01-01T12:00:00',
            'file_hash': 'abcd1234567890abcd1234567890abcd1234567890abcd1234567890abcd1234',
            'format': 'JPEG',
            'dimensions': [1920, 1080]
        }
    
    @pytest.fixture
    def sample_metadata_2(self):
        """Create second sample image metadata for testing."""
        return {
            'filename': 'test2.png',
            'relative_path': 'photos/test2.png',
            'absolute_path': '/full/path/to/photos/test2.png',
            'size_bytes': 2048,
            'modified_time': '2024-01-01T13:00:00',
            'file_hash': 'efgh5678901234efgh5678901234efgh5678901234efgh5678901234efgh5678',
            'format': 'PNG',
            'dimensions': [1280, 720]
        }
    
    def test_index_initialization(self):
        """Test ImageIndex initialization."""
        source_path = "/test/path"
        index = ImageIndex(source_path)
        
        assert index.source_path == source_path
        assert index.scan_timestamp is not None
        assert index.images == []
        assert index.total_images == 0
        
        # Check that timestamp is in ISO format
        datetime.fromisoformat(index.scan_timestamp)  # Should not raise
    
    def test_add_image(self, sample_metadata):
        """Test adding an image to the index."""
        index = ImageIndex("/test/path")
        index.add_image(sample_metadata)
        
        assert len(index.images) == 1
        assert index.images[0] == sample_metadata
        assert index.total_images == 1
    
    def test_add_multiple_images(self, sample_metadata, sample_metadata_2):
        """Test adding multiple images to the index."""
        index = ImageIndex("/test/path")
        index.add_image(sample_metadata)
        index.add_image(sample_metadata_2)
        
        assert len(index.images) == 2
        assert index.total_images == 2
        assert sample_metadata in index.images
        assert sample_metadata_2 in index.images
    
    def test_remove_image_by_path(self, sample_metadata, sample_metadata_2):
        """Test removing an image from the index by file path."""
        index = ImageIndex("/test/path")
        index.add_image(sample_metadata)
        index.add_image(sample_metadata_2)
        
        # Remove first image
        result = index.remove_image(sample_metadata['absolute_path'])
        
        assert result == True
        assert len(index.images) == 1
        assert index.total_images == 1
        assert sample_metadata not in index.images
        assert sample_metadata_2 in index.images
    
    def test_remove_image_not_found(self, sample_metadata):
        """Test removing a non-existent image returns False."""
        index = ImageIndex("/test/path")
        index.add_image(sample_metadata)
        
        result = index.remove_image("/nonexistent/path.jpg")
        
        assert result == False
        assert len(index.images) == 1
        assert index.total_images == 1
    
    def test_find_image_by_hash(self, sample_metadata, sample_metadata_2):
        """Test finding an image by its hash."""
        index = ImageIndex("/test/path")
        index.add_image(sample_metadata)
        index.add_image(sample_metadata_2)
        
        found = index.find_image_by_hash(sample_metadata['file_hash'])
        
        assert found == sample_metadata
        
        # Test with non-existent hash
        not_found = index.find_image_by_hash("nonexistent_hash")
        assert not_found is None
    
    def test_find_images_by_filename(self, sample_metadata, sample_metadata_2):
        """Test finding images by filename."""
        index = ImageIndex("/test/path")
        index.add_image(sample_metadata)
        index.add_image(sample_metadata_2)
        
        # Create duplicate filename with different hash
        duplicate_metadata = sample_metadata.copy()
        duplicate_metadata['file_hash'] = 'different_hash_1234567890'
        duplicate_metadata['absolute_path'] = '/different/path/test.jpg'
        index.add_image(duplicate_metadata)
        
        found = index.find_images_by_filename('test.jpg')
        
        assert len(found) == 2
        assert sample_metadata in found
        assert duplicate_metadata in found
        
        # Test with non-existent filename
        not_found = index.find_images_by_filename('nonexistent.jpg')
        assert not_found == []
    
    def test_update_statistics(self, sample_metadata, sample_metadata_2):
        """Test updating index statistics."""
        index = ImageIndex("/test/path")
        
        # Initially should be 0
        assert index.total_images == 0
        
        # Add images but don't update stats
        index.images.append(sample_metadata)
        index.images.append(sample_metadata_2)
        
        # Stats should still be 0 until we call update
        assert index.total_images == 0
        
        # Update statistics
        index.update_statistics()
        
        assert index.total_images == 2
    
    def test_to_dict(self, sample_metadata):
        """Test converting index to dictionary."""
        source_path = "/test/path"
        index = ImageIndex(source_path)
        index.add_image(sample_metadata)
        
        result = index.to_dict()
        
        assert isinstance(result, dict)
        assert result['source_path'] == source_path
        assert result['total_images'] == 1
        assert 'scan_timestamp' in result
        assert result['images'] == [sample_metadata]
    
    def test_from_dict(self, sample_metadata):
        """Test creating index from dictionary."""
        data = {
            'source_path': '/test/path',
            'scan_timestamp': '2024-01-01T12:00:00',
            'total_images': 1,
            'images': [sample_metadata]
        }
        
        index = ImageIndex.from_dict(data)
        
        assert index.source_path == data['source_path']
        assert index.scan_timestamp == data['scan_timestamp']
        assert index.total_images == data['total_images']
        assert index.images == data['images']
    
    def test_from_dict_empty(self):
        """Test creating index from empty dictionary."""
        data = {
            'source_path': '/test/path',
            'scan_timestamp': '2024-01-01T12:00:00',
            'total_images': 0,
            'images': []
        }
        
        index = ImageIndex.from_dict(data)
        
        assert index.source_path == data['source_path']
        assert index.scan_timestamp == data['scan_timestamp']
        assert index.total_images == 0
        assert index.images == []
    
    def test_from_dict_invalid_data(self):
        """Test creating index from invalid dictionary raises error."""
        # Missing required fields
        invalid_data = {
            'source_path': '/test/path',
            # missing scan_timestamp, total_images, images
        }
        
        with pytest.raises(KeyError):
            ImageIndex.from_dict(invalid_data)
    
    def test_to_dict_from_dict_roundtrip(self, sample_metadata, sample_metadata_2):
        """Test that to_dict and from_dict are inverse operations."""
        original_index = ImageIndex("/test/path")
        original_index.add_image(sample_metadata)
        original_index.add_image(sample_metadata_2)
        
        # Convert to dict and back
        data = original_index.to_dict()
        restored_index = ImageIndex.from_dict(data)
        
        assert restored_index.source_path == original_index.source_path
        assert restored_index.scan_timestamp == original_index.scan_timestamp
        assert restored_index.total_images == original_index.total_images
        assert restored_index.images == original_index.images
    
    def test_large_index_performance(self):
        """Test performance with a large number of images."""
        index = ImageIndex("/test/path")
        
        # Add 1000 fake images
        for i in range(1000):
            metadata = {
                'filename': f'image_{i:04d}.jpg',
                'relative_path': f'images/image_{i:04d}.jpg',
                'absolute_path': f'/full/path/images/image_{i:04d}.jpg',
                'size_bytes': 1024 * i,
                'modified_time': '2024-01-01T12:00:00',
                'file_hash': f'hash_{i:064d}',
                'format': 'JPEG',
                'dimensions': [1920, 1080]
            }
            index.add_image(metadata)
        
        assert index.total_images == 1000
        
        # Test search performance
        found = index.find_image_by_hash('hash_0000000000000000000000000000000000000000000000000000000000000500')
        assert found is not None
        assert found['filename'] == 'image_0500.jpg'
    
    def test_duplicate_hash_handling(self, sample_metadata):
        """Test handling of images with duplicate hashes."""
        index = ImageIndex("/test/path")
        
        # Add original image
        index.add_image(sample_metadata)
        
        # Create duplicate with same hash but different path
        duplicate = sample_metadata.copy()
        duplicate['absolute_path'] = '/different/path/test.jpg'
        duplicate['relative_path'] = 'different/test.jpg'
        
        index.add_image(duplicate)
        
        assert index.total_images == 2
        
        # Find by hash should return first one found
        found = index.find_image_by_hash(sample_metadata['file_hash'])
        assert found == sample_metadata  # Should return first added