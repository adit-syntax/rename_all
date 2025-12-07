"""Unit tests for CLI argument parsing."""

import pytest
import tempfile
import os
from pathlib import Path

from src.cli import parse_arguments, main
from src.models import Config


class TestParseArguments:
    """Test suite for parse_arguments function."""
    
    def test_minimal_required_arguments(self, tmp_path):
        """Test parsing with only required directory argument."""
        args = [str(tmp_path)]
        config = parse_arguments(args)
        
        assert config.source_directory == str(tmp_path)
        assert config.prefix is None
        assert config.suffix is None
        assert config.start_number == 1
        assert config.number_padding == 2
        assert config.extension_filter is None
        assert config.pattern_filter is None
        assert config.dry_run is True
    
    def test_with_prefix(self, tmp_path):
        """Test parsing with prefix argument."""
        args = [str(tmp_path), '--prefix', 'test']
        config = parse_arguments(args)
        
        assert config.prefix == 'test'
        assert config.source_directory == str(tmp_path)
    
    def test_with_suffix(self, tmp_path):
        """Test parsing with suffix argument."""
        args = [str(tmp_path), '--suffix', 'backup']
        config = parse_arguments(args)
        
        assert config.suffix == 'backup'
    
    def test_with_start_number(self, tmp_path):
        """Test parsing with custom start number."""
        args = [str(tmp_path), '--start-number', '10']
        config = parse_arguments(args)
        
        assert config.start_number == 10
    
    def test_with_padding(self, tmp_path):
        """Test parsing with custom padding."""
        args = [str(tmp_path), '--padding', '4']
        config = parse_arguments(args)
        
        assert config.number_padding == 4
    
    def test_with_extension_filter(self, tmp_path):
        """Test parsing with extension filter."""
        args = [str(tmp_path), '--extension-filter', '.txt']
        config = parse_arguments(args)
        
        assert config.extension_filter == '.txt'
    
    def test_with_pattern_filter(self, tmp_path):
        """Test parsing with pattern filter."""
        args = [str(tmp_path), '--pattern-filter', 'test_*']
        config = parse_arguments(args)
        
        assert config.pattern_filter == 'test_*'
    
    def test_dry_run_default(self, tmp_path):
        """Test that dry-run is True by default."""
        args = [str(tmp_path)]
        config = parse_arguments(args)
        
        assert config.dry_run is True
    
    def test_explicit_dry_run(self, tmp_path):
        """Test explicit --dry-run flag."""
        args = [str(tmp_path), '--dry-run']
        config = parse_arguments(args)
        
        assert config.dry_run is True
    
    def test_no_dry_run(self, tmp_path):
        """Test --no-dry-run flag."""
        args = [str(tmp_path), '--no-dry-run']
        config = parse_arguments(args)
        
        assert config.dry_run is False
    
    def test_all_arguments_combined(self, tmp_path):
        """Test parsing with all arguments specified."""
        args = [
            str(tmp_path),
            '--prefix', 'assignment',
            '--suffix', 'v1',
            '--start-number', '5',
            '--padding', '3',
            '--extension-filter', '.cpp',
            '--pattern-filter', 'test_*',
            '--no-dry-run'
        ]
        config = parse_arguments(args)
        
        assert config.source_directory == str(tmp_path)
        assert config.prefix == 'assignment'
        assert config.suffix == 'v1'
        assert config.start_number == 5
        assert config.number_padding == 3
        assert config.extension_filter == '.cpp'
        assert config.pattern_filter == 'test_*'
        assert config.dry_run is False
    
    def test_nonexistent_directory_error(self):
        """Test error when directory doesn't exist."""
        args = ['/nonexistent/directory/path']
        
        with pytest.raises(SystemExit):
            parse_arguments(args)
    
    def test_file_instead_of_directory_error(self, tmp_path):
        """Test error when path is a file, not a directory."""
        # Create a temporary file
        test_file = tmp_path / "test.txt"
        test_file.write_text("test")
        
        args = [str(test_file)]
        
        with pytest.raises(SystemExit):
            parse_arguments(args)
    
    def test_negative_padding_error(self, tmp_path):
        """Test error when padding is negative."""
        args = [str(tmp_path), '--padding', '-1']
        
        with pytest.raises(SystemExit):
            parse_arguments(args)
    
    def test_invalid_start_number_type(self, tmp_path):
        """Test error when start-number is not an integer."""
        args = [str(tmp_path), '--start-number', 'abc']
        
        with pytest.raises(SystemExit):
            parse_arguments(args)
    
    def test_invalid_padding_type(self, tmp_path):
        """Test error when padding is not an integer."""
        args = [str(tmp_path), '--padding', 'xyz']
        
        with pytest.raises(SystemExit):
            parse_arguments(args)
    
    def test_help_flag(self):
        """Test that --help flag exits gracefully."""
        args = ['--help']
        
        with pytest.raises(SystemExit) as exc_info:
            parse_arguments(args)
        
        # Help should exit with code 0
        assert exc_info.value.code == 0
    
    def test_missing_required_directory(self):
        """Test error when required directory argument is missing."""
        args = ['--prefix', 'test']
        
        with pytest.raises(SystemExit):
            parse_arguments(args)
    
    def test_zero_padding(self, tmp_path):
        """Test parsing with zero padding."""
        args = [str(tmp_path), '--padding', '0']
        config = parse_arguments(args)
        
        assert config.number_padding == 0
    
    def test_zero_start_number(self, tmp_path):
        """Test parsing with zero as start number."""
        args = [str(tmp_path), '--start-number', '0']
        config = parse_arguments(args)
        
        assert config.start_number == 0
    
    def test_negative_start_number(self, tmp_path):
        """Test parsing with negative start number (should be allowed)."""
        args = [str(tmp_path), '--start-number', '-5']
        config = parse_arguments(args)
        
        assert config.start_number == -5
    
    def test_extension_filter_without_dot(self, tmp_path):
        """Test extension filter without leading dot."""
        args = [str(tmp_path), '--extension-filter', 'txt']
        config = parse_arguments(args)
        
        assert config.extension_filter == 'txt'
    
    def test_special_characters_in_prefix(self, tmp_path):
        """Test prefix with special characters."""
        args = [str(tmp_path), '--prefix', 'test-file_v2']
        config = parse_arguments(args)
        
        assert config.prefix == 'test-file_v2'
    
    def test_special_characters_in_suffix(self, tmp_path):
        """Test suffix with special characters."""
        args = [str(tmp_path), '--suffix', 'backup_2024']
        config = parse_arguments(args)
        
        assert config.suffix == 'backup_2024'
    
    def test_both_filters_combined(self, tmp_path):
        """Test using both extension and pattern filters together."""
        args = [
            str(tmp_path),
            '--extension-filter', '.py',
            '--pattern-filter', 'test_*'
        ]
        config = parse_arguments(args)
        
        assert config.extension_filter == '.py'
        assert config.pattern_filter == 'test_*'
    
    def test_large_padding_value(self, tmp_path):
        """Test with large padding value."""
        args = [str(tmp_path), '--padding', '10']
        config = parse_arguments(args)
        
        assert config.number_padding == 10
    
    def test_large_start_number(self, tmp_path):
        """Test with large start number."""
        args = [str(tmp_path), '--start-number', '1000']
        config = parse_arguments(args)
        
        assert config.start_number == 1000
    
    def test_empty_prefix(self, tmp_path):
        """Test with empty string as prefix."""
        args = [str(tmp_path), '--prefix', '']
        config = parse_arguments(args)
        
        assert config.prefix == ''
    
    def test_empty_suffix(self, tmp_path):
        """Test with empty string as suffix."""
        args = [str(tmp_path), '--suffix', '']
        config = parse_arguments(args)
        
        assert config.suffix == ''
    
    def test_prefix_and_suffix_combined(self, tmp_path):
        """Test using both prefix and suffix together."""
        args = [
            str(tmp_path),
            '--prefix', 'pre',
            '--suffix', 'suf'
        ]
        config = parse_arguments(args)
        
        assert config.prefix == 'pre'
        assert config.suffix == 'suf'
    
    def test_all_numbering_options(self, tmp_path):
        """Test all numbering-related options together."""
        args = [
            str(tmp_path),
            '--start-number', '100',
            '--padding', '5'
        ]
        config = parse_arguments(args)
        
        assert config.start_number == 100
        assert config.number_padding == 5


class TestMain:
    """Test suite for main function."""
    
    def test_main_success_dry_run(self, tmp_path):
        """Test main function with successful dry-run."""
        # Create some test files
        (tmp_path / "file1.txt").write_text("test")
        (tmp_path / "file2.txt").write_text("test")
        
        args = [str(tmp_path), '--prefix', 'test']
        exit_code = main(args)
        
        assert exit_code == 0
    
    def test_main_success_no_files(self, tmp_path):
        """Test main function with empty directory."""
        args = [str(tmp_path)]
        exit_code = main(args)
        
        assert exit_code == 0
    
    def test_main_invalid_directory(self):
        """Test main function with invalid directory."""
        args = ['/nonexistent/path']
        
        # parse_arguments will raise SystemExit for invalid directory
        with pytest.raises(SystemExit) as exc_info:
            main(args)
        
        # Should exit with non-zero code
        assert exc_info.value.code != 0
    
    def test_main_with_actual_rename(self, tmp_path):
        """Test main function with actual file renaming."""
        # Create test files
        file1 = tmp_path / "original1.txt"
        file2 = tmp_path / "original2.txt"
        file1.write_text("content1")
        file2.write_text("content2")
        
        args = [str(tmp_path), '--prefix', 'renamed', '--no-dry-run']
        exit_code = main(args)
        
        assert exit_code == 0
        
        # Verify files were renamed
        renamed_files = list(tmp_path.glob("renamed-*.txt"))
        assert len(renamed_files) == 2
    
    def test_main_default_values(self, tmp_path):
        """Test that main uses correct default values."""
        (tmp_path / "test.txt").write_text("test")
        
        args = [str(tmp_path)]
        exit_code = main(args)
        
        # Should succeed with defaults
        assert exit_code == 0
