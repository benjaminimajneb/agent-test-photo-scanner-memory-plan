# Photo Scanner Memory Plan - Detailed Project Plan

## Project Overview
An application that scans directories for images, creates indexes, compares between source and target directories, and synchronizes missing images while persisting data between sessions.

## Requirements Analysis
1. **Image Scanning**: Scan source directory/drive for all image formats
2. **Index Creation**: Create complete list/index of found images
3. **Comparison**: Compare source index with target directory index
4. **Synchronization**: Copy missing images from source to target
5. **Index Updates**: Update target index after copying
6. **Persistence**: Save indexes between application sessions
7. **Testing**: Full unit and functional test coverage
8. **TDD Approach**: Tests first, then implementation

## Technical Stack
- **Language**: Python 3.8+
- **Image Processing**: Pillow (PIL)
- **File Operations**: Built-in os, pathlib
- **Data Persistence**: JSON files
- **Testing**: pytest
- **CLI Interface**: argparse or click

## Project Structure
```
/workspace/
├── src/
│   ├── __init__.py
│   ├── scanner.py          # Main image scanning logic
│   ├── indexer.py          # Index creation and management
│   ├── comparator.py       # Compare source vs target
│   ├── synchronizer.py     # Copy missing images
│   ├── persistence.py      # Save/load indexes
│   └── cli.py             # Command line interface
├── tests/
│   ├── __init__.py
│   ├── test_scanner.py
│   ├── test_indexer.py
│   ├── test_comparator.py
│   ├── test_synchronizer.py
│   ├── test_persistence.py
│   ├── test_cli.py
│   └── test_integration.py
├── requirements.txt
├── setup.py
├── pytest.ini
└── PROJECT_PLAN.md (this file)
```

## Implementation Plan

### Phase 1: Project Setup and Core Structure
- [PENDING] Set up Python project structure
- [PENDING] Create requirements.txt with dependencies
- [PENDING] Set up pytest configuration
- [PENDING] Create basic module files with docstrings

### Phase 2: Image Scanner Module (TDD)
- [PENDING] Write tests for image file detection
- [PENDING] Write tests for supported image formats
- [PENDING] Write tests for recursive directory scanning
- [PENDING] Implement image scanner functionality
- [PENDING] Test edge cases (permissions, broken files, etc.)

### Phase 3: Index Management Module (TDD)
- [PENDING] Write tests for image metadata extraction
- [PENDING] Write tests for index data structure
- [PENDING] Write tests for index serialization
- [PENDING] Implement index creation and management
- [PENDING] Test with various image types and sizes

### Phase 4: Persistence Module (TDD)
- [PENDING] Write tests for JSON save/load operations
- [PENDING] Write tests for index file validation
- [PENDING] Write tests for backup/recovery scenarios
- [PENDING] Implement persistence functionality
- [PENDING] Test data integrity and error handling

### Phase 5: Comparison Module (TDD)
- [PENDING] Write tests for index comparison logic
- [PENDING] Write tests for missing file detection
- [PENDING] Write tests for duplicate handling
- [PENDING] Implement comparison functionality
- [PENDING] Test performance with large datasets

### Phase 6: Synchronization Module (TDD)
- [PENDING] Write tests for file copying operations
- [PENDING] Write tests for directory structure preservation
- [PENDING] Write tests for conflict resolution
- [PENDING] Implement synchronization functionality
- [PENDING] Test with various file sizes and types

### Phase 7: CLI Interface (TDD)
- [PENDING] Write tests for command line parsing
- [PENDING] Write tests for user interaction flows
- [PENDING] Write tests for error reporting
- [PENDING] Implement CLI interface
- [PENDING] Test user experience scenarios

### Phase 8: Integration Testing
- [PENDING] Write end-to-end functional tests
- [PENDING] Test complete workflow scenarios
- [PENDING] Performance testing with large datasets
- [PENDING] Error recovery and edge case testing
- [PENDING] User acceptance testing scenarios

### Phase 9: Documentation and Polish
- [PENDING] Update README with usage instructions
- [PENDING] Add inline code documentation
- [PENDING] Create usage examples
- [PENDING] Final code review and cleanup

## Supported Image Formats
- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- BMP (.bmp)
- TIFF (.tiff, .tif)
- WebP (.webp)
- Additional formats as supported by Pillow

## Index Data Structure
```json
{
  "scan_timestamp": "2024-01-01T12:00:00Z",
  "source_path": "/path/to/source",
  "total_images": 1234,
  "images": [
    {
      "filename": "photo1.jpg",
      "relative_path": "subfolder/photo1.jpg",
      "absolute_path": "/full/path/to/photo1.jpg",
      "size_bytes": 2048576,
      "modified_time": "2024-01-01T10:30:00Z",
      "file_hash": "sha256_hash_here",
      "format": "JPEG",
      "dimensions": [1920, 1080]
    }
  ]
}
```

## Progress Tracking
**Current Status**: IMPLEMENTING IMAGE SCANNER (TDD)
**Last Updated**: 2024-01-01
**Current Task**: Writing tests for comparator module (index comparison logic)
**Next Task**: Implement comparator methods to pass new tests

## TDD Status
- ✅ Tests written for ImageScanner (14 tests total)
- ✅ Project structure setup complete
- ✅ Scanner implementation COMPLETE (14/14 tests passing!)
- ✅ Indexer tests written (15 tests total)
- ✅ Indexer implementation COMPLETE (15/15 tests passing!)
- ✅ Persistence tests written (22 tests total)
- ✅ Persistence implementation COMPLETE (22/22 tests passing!)
- **🎉 TOTAL: 51/51 tests passing across all core modules!**
- 🔄 Moving to Phase 5: Comparator tests

## Notes and Decisions
- Using SHA256 hashes for file comparison (more reliable than just filename/size)
- JSON for persistence (human-readable, widely supported)
- Pillow for image format detection and metadata
- pytest for comprehensive testing framework
- Modular design for easier testing and maintenance

## Completed Items
1. ✅ Project structure created (src/, tests/, requirements.txt, etc.)
2. ✅ Dependencies installed and configured  
3. ✅ pytest configuration set up with coverage
4. ✅ All module files created with proper docstrings and structure
5. ✅ Comprehensive test suite written for ImageScanner (14 tests)
6. ✅ TDD environment working - tests running and failing as expected
7. ✅ ImageScanner implementation COMPLETE - all 14 tests passing!
   - ✅ is_image_file: Checks file extensions (case-insensitive)
   - ✅ calculate_file_hash: SHA256 hash calculation with chunked reading
   - ✅ extract_metadata: PIL-based metadata extraction with error handling
   - ✅ scan_directory: Recursive/non-recursive directory scanning with permission checks
8. ✅ ImageIndex implementation COMPLETE - all 15 tests passing!
   - ✅ add_image: Add images to index with automatic total_images update
   - ✅ remove_image: Remove images by absolute path with boolean return
   - ✅ find_image_by_hash: Fast hash-based image lookup
   - ✅ find_images_by_filename: Find multiple images with same filename
   - ✅ update_statistics: Update index statistics from current data
   - ✅ to_dict/from_dict: Serialization and deserialization with validation
9. ✅ IndexPersistence implementation COMPLETE - all 22 tests passing!
   - ✅ save_index: JSON serialization with optional backup creation
   - ✅ load_index: JSON deserialization with validation
   - ✅ list_indexes: Directory scanning with backup file filtering
   - ✅ delete_index: Safe file deletion with error handling
   - ✅ validate_index_file: JSON schema validation with required fields
   - ✅ create_backup/restore_from_backup: Backup management with timestamps

## Issues Encountered
[None yet - will track any problems and solutions here]

## Testing Strategy
1. Unit tests for each module (90%+ coverage target)
2. Integration tests for module interactions
3. Functional tests for complete workflows
4. Performance tests for large datasets
5. Error handling tests for edge cases