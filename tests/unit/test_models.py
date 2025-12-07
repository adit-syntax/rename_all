"""Unit tests for data models."""

import pytest
from src.models import Config, FileInfo, RenameOperation, RenameResults, FileFilters


def test_config_creation():
    """Test that Config can be created with required parameters."""
    config = Config(source_directory="/test/dir")
    assert config.source_directory == "/test/dir"
    assert config.prefix is None
    assert config.suffix is None
    assert config.start_number == 1
    assert config.number_padding == 2
    assert config.dry_run is True


def test_config_with_all_parameters():
    """Test Config creation with all parameters."""
    config = Config(
        source_directory="/test/dir",
        prefix="test",
        suffix="backup",
        start_number=10,
        number_padding=3,
        extension_filter=".txt",
        pattern_filter="*.log",
        dry_run=False
    )
    assert config.source_directory == "/test/dir"
    assert config.prefix == "test"
    assert config.suffix == "backup"
    assert config.start_number == 10
    assert config.number_padding == 3
    assert config.extension_filter == ".txt"
    assert config.pattern_filter == "*.log"
    assert config.dry_run is False


def test_file_info_creation():
    """Test FileInfo creation."""
    file_info = FileInfo(
        original_path="/test/file.txt",
        original_name="file.txt",
        extension=".txt"
    )
    assert file_info.original_path == "/test/file.txt"
    assert file_info.original_name == "file.txt"
    assert file_info.extension == ".txt"


def test_rename_operation_success():
    """Test RenameOperation for successful operation."""
    operation = RenameOperation(
        original_path="/test/old.txt",
        new_path="/test/new.txt",
        original_name="old.txt",
        new_name="new.txt",
        success=True
    )
    assert operation.success is True
    assert operation.error_message is None


def test_rename_operation_failure():
    """Test RenameOperation for failed operation."""
    operation = RenameOperation(
        original_path="/test/old.txt",
        new_path="/test/new.txt",
        original_name="old.txt",
        new_name="new.txt",
        success=False,
        error_message="Permission denied"
    )
    assert operation.success is False
    assert operation.error_message == "Permission denied"


def test_rename_results_creation():
    """Test RenameResults creation."""
    results = RenameResults(
        operations=[],
        total_files=10,
        successful=8,
        failed=1,
        skipped=1
    )
    assert results.total_files == 10
    assert results.successful == 8
    assert results.failed == 1
    assert results.skipped == 1


def test_file_filters_creation():
    """Test FileFilters creation."""
    filters = FileFilters(extension=".txt", pattern="test*")
    assert filters.extension == ".txt"
    assert filters.pattern == "test*"
