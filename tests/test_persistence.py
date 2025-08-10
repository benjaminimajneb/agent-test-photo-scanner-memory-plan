"""
Tests for the Persistence Module

These tests follow TDD principles - tests are written first,
then implementation follows to make the tests pass.
"""

import pytest
import tempfile
import shutil
import json
import os
from pathlib import Path
from datetime import datetime

from src.persistence import IndexPersistence
from src.indexer import ImageIndex


class TestIndexPersistence:
    """Test cases for IndexPersistence class."""
    
    @pytest.fixture
    def temp_storage_dir(self):
        """Create a temporary storage directory for testing."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def sample_index(self):
        """Create a sample ImageIndex for testing."""
        index = ImageIndex("/test/source/path")
        
        # Add sample images
        sample_images = [
            {
                'filename': 'test1.jpg',
                'relative_path': 'photos/test1.jpg',
                'absolute_path': '/test/source/path/photos/test1.jpg',
                'size_bytes': 1024,
                'modified_time': '2024-01-01T12:00:00',
                'file_hash': 'hash1234567890abcdef1234567890abcdef1234567890abcdef1234567890',
                'format': 'JPEG',
                'dimensions': [1920, 1080]
            },
            {
                'filename': 'test2.png',
                'relative_path': 'images/test2.png',
                'absolute_path': '/test/source/path/images/test2.png',
                'size_bytes': 2048,
                'modified_time': '2024-01-01T13:00:00',
                'file_hash': 'hashfedcba0987654321fedcba0987654321fedcba0987654321fedcba09',
                'format': 'PNG',
                'dimensions': [1280, 720]
            }
        ]
        
        for img in sample_images:
            index.add_image(img)
        
        return index
    
    def test_persistence_initialization(self, temp_storage_dir):
        """Test IndexPersistence initialization."""
        persistence = IndexPersistence(temp_storage_dir)
        
        assert persistence.storage_directory == Path(temp_storage_dir)
        assert persistence.storage_directory.exists()
        assert persistence.storage_directory.is_dir()
    
    def test_persistence_initialization_default_dir(self):
        """Test IndexPersistence initialization with default directory."""
        persistence = IndexPersistence()
        
        expected_dir = Path("~/.photo_scanner").expanduser()
        assert persistence.storage_directory == expected_dir
        # Directory should be created
        assert persistence.storage_directory.exists()
        
        # Clean up
        shutil.rmtree(persistence.storage_directory)
    
    def test_save_index_success(self, temp_storage_dir, sample_index):
        """Test successful index saving."""
        persistence = IndexPersistence(temp_storage_dir)
        
        result = persistence.save_index(sample_index, "test_index")
        
        assert result == True
        
        # Check that file was created
        index_file = Path(temp_storage_dir) / "test_index.json"
        assert index_file.exists()
        
        # Check file contents
        with open(index_file, 'r') as f:
            data = json.load(f)
        
        assert data['source_path'] == sample_index.source_path
        assert data['total_images'] == sample_index.total_images
        assert len(data['images']) == 2
    
    def test_save_index_with_backup(self, temp_storage_dir, sample_index):
        """Test saving index with backup creation."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save initial index
        persistence.save_index(sample_index, "test_index")
        
        # Modify index and save again (should create backup)
        sample_index.add_image({
            'filename': 'test3.gif',
            'relative_path': 'test3.gif',
            'absolute_path': '/test/source/path/test3.gif',
            'size_bytes': 512,
            'modified_time': '2024-01-01T14:00:00',
            'file_hash': 'hash999999999999999999999999999999999999999999999999999999',
            'format': 'GIF',
            'dimensions': [800, 600]
        })
        
        result = persistence.save_index(sample_index, "test_index", create_backup=True)
        
        assert result == True
        
        # Check that backup was created
        backup_files = list(Path(temp_storage_dir).glob("test_index_backup_*.json"))
        assert len(backup_files) == 1
    
    def test_save_index_no_backup(self, temp_storage_dir, sample_index):
        """Test saving index without backup creation."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save initial index
        persistence.save_index(sample_index, "test_index")
        
        # Save again without backup
        result = persistence.save_index(sample_index, "test_index", create_backup=False)
        
        assert result == True
        
        # Check that no backup was created
        backup_files = list(Path(temp_storage_dir).glob("test_index_backup_*.json"))
        assert len(backup_files) == 0
    
    def test_load_index_success(self, temp_storage_dir, sample_index):
        """Test successful index loading."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save index first
        persistence.save_index(sample_index, "test_index")
        
        # Load it back
        loaded_index = persistence.load_index("test_index")
        
        assert loaded_index is not None
        assert loaded_index.source_path == sample_index.source_path
        assert loaded_index.total_images == sample_index.total_images
        assert len(loaded_index.images) == len(sample_index.images)
        assert loaded_index.images == sample_index.images
    
    def test_load_index_not_found(self, temp_storage_dir):
        """Test loading non-existent index returns None."""
        persistence = IndexPersistence(temp_storage_dir)
        
        loaded_index = persistence.load_index("nonexistent_index")
        
        assert loaded_index is None
    
    def test_load_index_invalid_json(self, temp_storage_dir):
        """Test loading index with invalid JSON returns None."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Create file with invalid JSON
        invalid_file = Path(temp_storage_dir) / "invalid_index.json"
        invalid_file.write_text("{ invalid json content")
        
        loaded_index = persistence.load_index("invalid_index")
        
        assert loaded_index is None
    
    def test_list_indexes_empty(self, temp_storage_dir):
        """Test listing indexes when directory is empty."""
        persistence = IndexPersistence(temp_storage_dir)
        
        indexes = persistence.list_indexes()
        
        assert indexes == []
    
    def test_list_indexes_with_files(self, temp_storage_dir, sample_index):
        """Test listing indexes with multiple saved indexes."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save multiple indexes
        persistence.save_index(sample_index, "index1")
        persistence.save_index(sample_index, "index2")
        persistence.save_index(sample_index, "index3")
        
        # Create non-JSON file (should be ignored)
        (Path(temp_storage_dir) / "not_an_index.txt").write_text("test")
        
        indexes = persistence.list_indexes()
        
        assert len(indexes) == 3
        assert "index1" in indexes
        assert "index2" in indexes
        assert "index3" in indexes
        assert "not_an_index" not in indexes
    
    def test_delete_index_success(self, temp_storage_dir, sample_index):
        """Test successful index deletion."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save index first
        persistence.save_index(sample_index, "test_index")
        
        # Verify it exists
        assert (Path(temp_storage_dir) / "test_index.json").exists()
        
        # Delete it
        result = persistence.delete_index("test_index")
        
        assert result == True
        assert not (Path(temp_storage_dir) / "test_index.json").exists()
    
    def test_delete_index_not_found(self, temp_storage_dir):
        """Test deleting non-existent index returns False."""
        persistence = IndexPersistence(temp_storage_dir)
        
        result = persistence.delete_index("nonexistent_index")
        
        assert result == False
    
    def test_validate_index_file_valid(self, temp_storage_dir, sample_index):
        """Test validation of valid index file."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save index
        persistence.save_index(sample_index, "test_index")
        index_file = Path(temp_storage_dir) / "test_index.json"
        
        result = persistence.validate_index_file(index_file)
        
        assert result == True
    
    def test_validate_index_file_invalid(self, temp_storage_dir):
        """Test validation of invalid index file."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Create invalid JSON file
        invalid_file = Path(temp_storage_dir) / "invalid.json"
        invalid_file.write_text("{ invalid json")
        
        result = persistence.validate_index_file(invalid_file)
        
        assert result == False
    
    def test_validate_index_file_missing_fields(self, temp_storage_dir):
        """Test validation of index file with missing required fields."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Create JSON with missing fields
        incomplete_data = {
            'source_path': '/test/path',
            # missing scan_timestamp, total_images, images
        }
        
        incomplete_file = Path(temp_storage_dir) / "incomplete.json"
        with open(incomplete_file, 'w') as f:
            json.dump(incomplete_data, f)
        
        result = persistence.validate_index_file(incomplete_file)
        
        assert result == False
    
    def test_validate_index_file_not_exists(self, temp_storage_dir):
        """Test validation of non-existent file."""
        persistence = IndexPersistence(temp_storage_dir)
        
        nonexistent_file = Path(temp_storage_dir) / "nonexistent.json"
        
        result = persistence.validate_index_file(nonexistent_file)
        
        assert result == False
    
    def test_create_backup(self, temp_storage_dir, sample_index):
        """Test backup file creation."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Create original file
        original_file = Path(temp_storage_dir) / "test_index.json"
        with open(original_file, 'w') as f:
            json.dump(sample_index.to_dict(), f)
        
        # Create backup
        backup_path = persistence.create_backup(original_file)
        
        assert backup_path.exists()
        assert backup_path.name.startswith("test_index_backup_")
        assert backup_path.name.endswith(".json")
        
        # Verify backup content matches original
        with open(backup_path, 'r') as f:
            backup_data = json.load(f)
        
        with open(original_file, 'r') as f:
            original_data = json.load(f)
        
        assert backup_data == original_data
    
    def test_restore_from_backup(self, temp_storage_dir, sample_index):
        """Test restoring an index from backup."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save original index
        persistence.save_index(sample_index, "test_index")
        
        # Create backup
        original_file = Path(temp_storage_dir) / "test_index.json"
        backup_path = persistence.create_backup(original_file)
        
        # Modify original file
        corrupted_data = {"corrupted": "data"}
        with open(original_file, 'w') as f:
            json.dump(corrupted_data, f)
        
        # Restore from backup
        result = persistence.restore_from_backup("test_index")
        
        assert result == True
        
        # Verify restoration
        with open(original_file, 'r') as f:
            restored_data = json.load(f)
        
        assert restored_data != corrupted_data
        assert restored_data['source_path'] == sample_index.source_path
    
    def test_restore_from_backup_no_backup(self, temp_storage_dir):
        """Test restore when no backup exists."""
        persistence = IndexPersistence(temp_storage_dir)
        
        result = persistence.restore_from_backup("nonexistent_index")
        
        assert result == False
    
    def test_save_load_roundtrip(self, temp_storage_dir, sample_index):
        """Test that save and load are inverse operations."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save index
        save_result = persistence.save_index(sample_index, "roundtrip_test")
        assert save_result == True
        
        # Load it back
        loaded_index = persistence.load_index("roundtrip_test")
        
        # Compare all attributes
        assert loaded_index.source_path == sample_index.source_path
        assert loaded_index.scan_timestamp == sample_index.scan_timestamp
        assert loaded_index.total_images == sample_index.total_images
        assert loaded_index.images == sample_index.images
    
    def test_concurrent_access_safety(self, temp_storage_dir, sample_index):
        """Test handling of concurrent access to the same index file."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Save index
        persistence.save_index(sample_index, "concurrent_test")
        
        # Simulate concurrent access by trying to save while file is "locked"
        index_file = Path(temp_storage_dir) / "concurrent_test.json"
        
        # This test mainly ensures no exceptions are thrown
        # In a real implementation, you might add file locking
        result = persistence.save_index(sample_index, "concurrent_test")
        assert result == True
    
    def test_large_index_persistence(self, temp_storage_dir):
        """Test persistence with a large index."""
        persistence = IndexPersistence(temp_storage_dir)
        
        # Create large index
        large_index = ImageIndex("/test/large/path")
        
        # Add many images
        for i in range(100):  # Reduced from 1000 for faster testing
            metadata = {
                'filename': f'image_{i:04d}.jpg',
                'relative_path': f'images/image_{i:04d}.jpg',
                'absolute_path': f'/test/large/path/images/image_{i:04d}.jpg',
                'size_bytes': 1024 * (i + 1),
                'modified_time': '2024-01-01T12:00:00',
                'file_hash': f'hash_{i:060d}',
                'format': 'JPEG',
                'dimensions': [1920, 1080]
            }
            large_index.add_image(metadata)
        
        # Save and load
        save_result = persistence.save_index(large_index, "large_index")
        assert save_result == True
        
        loaded_index = persistence.load_index("large_index")
        assert loaded_index is not None
        assert loaded_index.total_images == 100
        assert len(loaded_index.images) == 100