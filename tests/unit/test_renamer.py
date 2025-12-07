"""Unit tests for the renaming engine error handling."""

import tempfile
import pytest
from pathlib import Path

from src.renamer import FileRenamer
from src.models import Config
from src.filesystem import Result


class TestRenamerErrorHandling:
    """Tests for error handling in the renaming engine."""
    
    def test_handles_permission_errors(self):
        """Test that renamer handles permission errors gracefully."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            file1 = Path(tmpdir) / "file1.txt"
            file2 = Path(tmpdir) / "file2.txt"
            file3 = Path(tmpdir) / "file3.txt"
            
            file1.touch()
            file2.touch()
            file3.touch()
            
            # Create config
            config = Config(
                source_directory=tmpdir,
                prefix="test",
                dry_run=False
            )
            
            renamer = FileRenamer(config)
            
            # Monkey-patch to simulate permission error on second file
            original_rename = renamer.filesystem.rename_file
            call_count = [0]
            
            def mock_rename(old_path, new_path):
                call_count[0] += 1
                if call_count[0] == 2:
                    return Result(success=False, error_message="Permission denied: Cannot rename file")
                return original_rename(old_path, new_path)
            
            renamer.filesystem.rename_file = mock_rename
            
            # Perform rename
            results = renamer.rename_files(dry_run=False)
            
            # Should have 1 failure and 2 successes
            assert results.total_files == 3
            assert results.failed == 1
            assert results.successful == 2
            
            # Failed operation should have error message
            failed_ops = [op for op in results.operations if not op.success]
            assert len(failed_ops) == 1
            assert "permission" in failed_ops[0].error_message.lower()
    
    def test_handles_nonexistent_files(self):
        """Test that renamer handles non-existent files gracefully."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            file1 = Path(tmpdir) / "file1.txt"
            file2 = Path(tmpdir) / "file2.txt"
            
            file1.touch()
            file2.touch()
            
            # Create config
            config = Config(
                source_directory=tmpdir,
                prefix="test",
                dry_run=False
            )
            
            renamer = FileRenamer(config)
            
            # Monkey-patch to simulate file not found error
            original_rename = renamer.filesystem.rename_file
            call_count = [0]
            
            def mock_rename(old_path, new_path):
                call_count[0] += 1
                if call_count[0] == 1:
                    return Result(success=False, error_message="Source file not found: file1.txt")
                return original_rename(old_path, new_path)
            
            renamer.filesystem.rename_file = mock_rename
            
            # Perform rename
            results = renamer.rename_files(dry_run=False)
            
            # Should have 1 failure and 1 success
            assert results.total_files == 2
            assert results.failed == 1
            assert results.successful == 1
            
            # Failed operation should have error message
            failed_ops = [op for op in results.operations if not op.success]
            assert len(failed_ops) == 1
            assert "not found" in failed_ops[0].error_message.lower()
    
    def test_handles_invalid_paths(self):
        """Test that renamer handles invalid paths gracefully."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            file1 = Path(tmpdir) / "file1.txt"
            file2 = Path(tmpdir) / "file2.txt"
            
            file1.touch()
            file2.touch()
            
            # Create config
            config = Config(
                source_directory=tmpdir,
                prefix="test",
                dry_run=False
            )
            
            renamer = FileRenamer(config)
            
            # Monkey-patch to simulate invalid path error
            original_rename = renamer.filesystem.rename_file
            
            def mock_rename(old_path, new_path):
                if "file1" in old_path:
                    return Result(success=False, error_message="OS error: Invalid path specified")
                return original_rename(old_path, new_path)
            
            renamer.filesystem.rename_file = mock_rename
            
            # Perform rename
            results = renamer.rename_files(dry_run=False)
            
            # Should have 1 failure and 1 success
            assert results.total_files == 2
            assert results.failed == 1
            assert results.successful == 1
            
            # Failed operation should have error message
            failed_ops = [op for op in results.operations if not op.success]
            assert len(failed_ops) == 1
            assert "invalid path" in failed_ops[0].error_message.lower() or "os error" in failed_ops[0].error_message.lower()
    
    def test_continues_after_multiple_errors(self):
        """Test that renamer continues processing after multiple errors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            files = []
            for i in range(5):
                file_path = Path(tmpdir) / f"file{i}.txt"
                file_path.touch()
                files.append(file_path)
            
            # Create config
            config = Config(
                source_directory=tmpdir,
                prefix="test",
                dry_run=False
            )
            
            renamer = FileRenamer(config)
            
            # Monkey-patch to simulate errors on files 1 and 3
            original_rename = renamer.filesystem.rename_file
            call_count = [0]
            
            def mock_rename(old_path, new_path):
                call_count[0] += 1
                if call_count[0] in [2, 4]:
                    return Result(success=False, error_message=f"Error on file {call_count[0]}")
                return original_rename(old_path, new_path)
            
            renamer.filesystem.rename_file = mock_rename
            
            # Perform rename
            results = renamer.rename_files(dry_run=False)
            
            # Should have 2 failures and 3 successes
            assert results.total_files == 5
            assert results.failed == 2
            assert results.successful == 3
            
            # All failed operations should have error messages
            failed_ops = [op for op in results.operations if not op.success]
            assert len(failed_ops) == 2
            for op in failed_ops:
                assert op.error_message is not None
                assert len(op.error_message) > 0
    
    def test_error_messages_contain_details(self):
        """Test that error messages contain sufficient detail."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test file
            file1 = Path(tmpdir) / "file1.txt"
            file1.touch()
            
            # Create config
            config = Config(
                source_directory=tmpdir,
                prefix="test",
                dry_run=False
            )
            
            renamer = FileRenamer(config)
            
            # Monkey-patch to simulate detailed error
            def mock_rename(old_path, new_path):
                return Result(
                    success=False,
                    error_message="Permission denied: Cannot write to destination directory /protected/path"
                )
            
            renamer.filesystem.rename_file = mock_rename
            
            # Perform rename
            results = renamer.rename_files(dry_run=False)
            
            # Check error message detail
            assert results.failed == 1
            failed_op = results.operations[0]
            assert not failed_op.success
            assert "permission" in failed_op.error_message.lower()
            assert "denied" in failed_op.error_message.lower()
            # Error message should be descriptive
            assert len(failed_op.error_message) > 20
