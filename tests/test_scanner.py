"""
Tests for the Image Scanner Module

These tests follow TDD principles - tests are written first,
then implementation follows to make the tests pass.
"""

import pytest
import tempfile
import os
from pathlib import Path
from PIL import Image
import shutil

from src.scanner import ImageScanner, SUPPORTED_EXTENSIONS


class TestImageScanner:
    """Test cases for ImageScanner class."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def sample_images(self, temp_dir):
        """Create sample image files for testing."""
        images = {}
        
        # Create a simple 100x100 red image
        img = Image.new('RGB', (100, 100), color='red')
        jpg_path = Path(temp_dir) / "test.jpg"
        img.save(jpg_path, 'JPEG')
        images['jpg'] = jpg_path
        
        # Create a simple 50x50 blue PNG
        img = Image.new('RGB', (50, 50), color='blue')
        png_path = Path(temp_dir) / "test.png"
        img.save(png_path, 'PNG')
        images['png'] = png_path
        
        # Create a non-image file
        txt_path = Path(temp_dir) / "test.txt"
        txt_path.write_text("This is not an image")
        images['txt'] = txt_path
        
        return images
    
    def test_scanner_initialization(self):
        """Test ImageScanner initialization."""
        scanner = ImageScanner()
        assert scanner.supported_extensions == SUPPORTED_EXTENSIONS
        assert scanner.scanned_files == []
    
    def test_scanner_initialization_custom_extensions(self):
        """Test ImageScanner initialization with custom extensions."""
        custom_extensions = {'.jpg', '.png'}
        scanner = ImageScanner(supported_extensions=custom_extensions)
        assert scanner.supported_extensions == custom_extensions
    
    def test_is_image_file_valid_extensions(self, sample_images):
        """Test is_image_file method with valid image extensions."""
        scanner = ImageScanner()
        
        # These should pass once implemented
        assert scanner.is_image_file(sample_images['jpg']) == True
        assert scanner.is_image_file(sample_images['png']) == True
        assert scanner.is_image_file(sample_images['txt']) == False
    
    def test_is_image_file_case_insensitive(self, temp_dir):
        """Test is_image_file method is case insensitive."""
        scanner = ImageScanner()
        
        # Create files with uppercase extensions
        jpg_upper = Path(temp_dir) / "test.JPG"
        jpg_upper.touch()
        
        assert scanner.is_image_file(jpg_upper) == True
    
    def test_extract_metadata_jpg(self, sample_images):
        """Test metadata extraction for JPEG files."""
        scanner = ImageScanner()
        metadata = scanner.extract_metadata(sample_images['jpg'])
        
        assert metadata['filename'] == 'test.jpg'
        assert metadata['format'] == 'JPEG'
        assert metadata['dimensions'] == [100, 100]
        assert 'size_bytes' in metadata
        assert 'modified_time' in metadata
        assert 'file_hash' in metadata
        assert 'absolute_path' in metadata
    
    def test_extract_metadata_png(self, sample_images):
        """Test metadata extraction for PNG files."""
        scanner = ImageScanner()
        metadata = scanner.extract_metadata(sample_images['png'])
        
        assert metadata['filename'] == 'test.png'
        assert metadata['format'] == 'PNG'
        assert metadata['dimensions'] == [50, 50]
    
    def test_calculate_file_hash_consistent(self, sample_images):
        """Test that file hash calculation is consistent."""
        scanner = ImageScanner()
        
        hash1 = scanner.calculate_file_hash(sample_images['jpg'])
        hash2 = scanner.calculate_file_hash(sample_images['jpg'])
        
        assert hash1 == hash2
        assert len(hash1) == 64  # SHA256 hex length
    
    def test_calculate_file_hash_different_files(self, sample_images):
        """Test that different files have different hashes."""
        scanner = ImageScanner()
        
        hash_jpg = scanner.calculate_file_hash(sample_images['jpg'])
        hash_png = scanner.calculate_file_hash(sample_images['png'])
        
        assert hash_jpg != hash_png
    
    def test_scan_directory_empty(self, temp_dir):
        """Test scanning an empty directory."""
        scanner = ImageScanner()
        results = scanner.scan_directory(temp_dir)
        
        assert results == []
    
    def test_scan_directory_with_images(self, temp_dir, sample_images):
        """Test scanning directory with image files."""
        scanner = ImageScanner()
        results = scanner.scan_directory(temp_dir)
        
        # Should find 2 images (jpg and png), not the txt file
        assert len(results) == 2
        
        # Check that results contain expected metadata
        filenames = {result['filename'] for result in results}
        assert 'test.jpg' in filenames
        assert 'test.png' in filenames
    
    def test_scan_directory_recursive(self, temp_dir):
        """Test recursive directory scanning."""
        scanner = ImageScanner()
        
        # Create subdirectory with image
        subdir = Path(temp_dir) / "subdir"
        subdir.mkdir()
        
        img = Image.new('RGB', (10, 10), color='green')
        sub_img_path = subdir / "sub_test.jpg"
        img.save(sub_img_path, 'JPEG')
        
        # Scan recursively
        results = scanner.scan_directory(temp_dir, recursive=True)
        assert len(results) == 1
        assert results[0]['filename'] == 'sub_test.jpg'
        
        # Scan non-recursively
        results_non_recursive = scanner.scan_directory(temp_dir, recursive=False)
        assert len(results_non_recursive) == 0
    
    def test_scan_directory_nonexistent(self):
        """Test scanning non-existent directory raises error."""
        scanner = ImageScanner()
        
        with pytest.raises(FileNotFoundError):
            scanner.scan_directory("/nonexistent/path")
    
    def test_scan_directory_permission_denied(self, temp_dir):
        """Test scanning directory with restricted permissions."""
        scanner = ImageScanner()
        
        # Create directory and remove read permissions
        restricted_dir = Path(temp_dir) / "restricted"
        restricted_dir.mkdir()
        os.chmod(restricted_dir, 0o000)
        
        try:
            with pytest.raises(PermissionError):
                scanner.scan_directory(str(restricted_dir))
        finally:
            # Restore permissions for cleanup
            os.chmod(restricted_dir, 0o755)


class TestSupportedExtensions:
    """Test supported image extensions."""
    
    def test_supported_extensions_contains_common_formats(self):
        """Test that supported extensions include common image formats."""
        assert '.jpg' in SUPPORTED_EXTENSIONS
        assert '.jpeg' in SUPPORTED_EXTENSIONS
        assert '.png' in SUPPORTED_EXTENSIONS
        assert '.gif' in SUPPORTED_EXTENSIONS
        assert '.bmp' in SUPPORTED_EXTENSIONS
        assert '.tiff' in SUPPORTED_EXTENSIONS
        assert '.webp' in SUPPORTED_EXTENSIONS