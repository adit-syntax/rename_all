"""Unit tests for filesystem operations."""

import os
import tempfile
import pytest
from pathlib import Path
from src.filesystem import FileSystem, Result
from src.models import FileFilters


class TestFileSystemListFiles:
    """Tests for the list_files method."""
    
    def test_list_files_no_filters(self):
        """Test listing all files without filters."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            (Path(temp_dir) / "file1.txt").touch()
            (Path(temp_dir) / "file2.py").touch()
            (Path(temp_dir) / "file3.cpp").touch()
            
            fs = FileSystem()
            filters = FileFilters()
            files = fs.list_files(temp_dir, filters)
            
            assert len(files) == 3
            filenames = {f.original_name for f in files}
            assert "file1.txt" in filenames
            assert "file2.py" in filenames
            assert "file3.cpp" in filenames
    
    def test_list_files_with_extension_filter(self):
        """Test listing files with extension filter."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            (Path(temp_dir) / "file1.txt").touch()
            (Path(temp_dir) / "file2.txt").touch()
            (Path(temp_dir) / "file3.py").touch()
            
            fs = FileSystem()
            filters = FileFilters(extension=".txt")
            files = fs.list_files(temp_dir, filters)
            
            assert len(files) == 2
            filenames = {f.original_name for f in files}
            assert "file1.txt" in filenames
            assert "file2.txt" in filenames
            assert "file3.py" not in filenames
    
    def test_list_files_with_pattern_filter(self):
        """Test listing files with pattern filter."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            (Path(temp_dir) / "test1.txt").touch()
            (Path(temp_dir) / "test2.txt").touch()
            (Path(temp_dir) / "other.txt").touch()
            
            fs = FileSystem()
            filters = FileFilters(pattern="test*")
            files = fs.list_files(temp_dir, filters)
            
            assert len(files) == 2
            filenames = {f.original_name for f in files}
            assert "test1.txt" in filenames
            assert "test2.txt" in filenames
            assert "other.txt" not in filenames
    
    def test_list_files_with_both_filters(self):
        """Test listing files with both extension and pattern filters."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            (Path(temp_dir) / "test1.txt").touch()
            (Path(temp_dir) / "test2.py").touch()
            (Path(temp_dir) / "other.txt").touch()
            
            fs = FileSystem()
            filters = FileFilters(extension=".txt", pattern="test*")
            files = fs.list_files(temp_dir, filters)
            
            assert len(files) == 1
            assert files[0].original_name == "test1.txt"
    
    def test_list_files_directory_not_found(self):
        """Test error handling when directory doesn't exist."""
        fs = FileSystem()
        filters = FileFilters()
        
        with pytest.raises(FileNotFoundError):
            fs.list_files("/nonexistent/directory", filters)
    
    def test_list_files_path_is_not_directory(self):
        """Test error handling when path is a file, not a directory."""
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_path = temp_file.name
        
        try:
            fs = FileSystem()
            filters = FileFilters()
            
            with pytest.raises(NotADirectoryError):
                fs.list_files(temp_path, filters)
        finally:
            os.unlink(temp_path)
    
    def test_list_files_empty_directory(self):
        """Test listing files in an empty directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            fs = FileSystem()
            filters = FileFilters()
            files = fs.list_files(temp_dir, filters)
            
            assert len(files) == 0


class TestFileSystemFileExists:
    """Tests for the file_exists method."""
    
    def test_file_exists_returns_true_for_existing_file(self):
        """Test that file_exists returns True for an existing file."""
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_path = temp_file.name
        
        try:
            fs = FileSystem()
            assert fs.file_exists(temp_path) is True
        finally:
            os.unlink(temp_path)
    
    def test_file_exists_returns_false_for_nonexistent_file(self):
        """Test that file_exists returns False for a nonexistent file."""
        fs = FileSystem()
        assert fs.file_exists("/nonexistent/file.txt") is False
    
    def test_file_exists_returns_true_for_directory(self):
        """Test that file_exists returns True for a directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            fs = FileSystem()
            assert fs.file_exists(temp_dir) is True


class TestFileSystemRenameFile:
    """Tests for the rename_file method."""
    
    def test_rename_file_success(self):
        """Test successful file rename."""
        with tempfile.TemporaryDirectory() as temp_dir:
            old_path = Path(temp_dir) / "old.txt"
            new_path = Path(temp_dir) / "new.txt"
            
            # Create the file
            old_path.touch()
            
            fs = FileSystem()
            result = fs.rename_file(str(old_path), str(new_path))
            
            assert result.success is True
            assert result.error_message is None
            assert not old_path.exists()
            assert new_path.exists()
    
    def test_rename_file_source_not_found(self):
        """Test error handling when source file doesn't exist."""
        with tempfile.TemporaryDirectory() as temp_dir:
            old_path = Path(temp_dir) / "nonexistent.txt"
            new_path = Path(temp_dir) / "new.txt"
            
            fs = FileSystem()
            result = fs.rename_file(str(old_path), str(new_path))
            
            assert result.success is False
            assert "not found" in result.error_message.lower()
    
    def test_rename_file_destination_exists(self):
        """Test error handling when destination file already exists."""
        with tempfile.TemporaryDirectory() as temp_dir:
            old_path = Path(temp_dir) / "old.txt"
            new_path = Path(temp_dir) / "new.txt"
            
            # Create both files
            old_path.touch()
            new_path.touch()
            
            fs = FileSystem()
            result = fs.rename_file(str(old_path), str(new_path))
            
            assert result.success is False
            assert "already exists" in result.error_message.lower()
    
    def test_rename_file_source_is_directory(self):
        """Test error handling when source is a directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            old_path = Path(temp_dir) / "old_dir"
            new_path = Path(temp_dir) / "new_dir"
            
            # Create a directory
            old_path.mkdir()
            
            fs = FileSystem()
            result = fs.rename_file(str(old_path), str(new_path))
            
            assert result.success is False
            assert "not a file" in result.error_message.lower()
    
    def test_rename_file_permission_denied(self):
        """Test error handling when permission is denied during rename."""
        with tempfile.TemporaryDirectory() as temp_dir:
            old_path = Path(temp_dir) / "old.txt"
            
            # Create the file
            old_path.touch()
            
            # Make the file read-only (simulate permission issue)
            os.chmod(old_path, 0o444)
            
            # Try to rename to a location that would require write permissions
            new_path = Path(temp_dir) / "subdir" / "new.txt"
            
            fs = FileSystem()
            result = fs.rename_file(str(old_path), str(new_path))
            
            # Clean up - restore permissions before directory cleanup
            os.chmod(old_path, 0o644)
            
            # The result should indicate failure (either permission or parent dir not found)
            assert result.success is False
            assert result.error_message is not None
