"""Integration tests for end-to-end scenarios of the Bulk File Renamer."""

import os
import sys
import tempfile
import shutil
from pathlib import Path
import pytest

from src.cli import main, parse_arguments
from src.models import Config
from src.renamer import FileRenamer


class TestEndToEndIntegration:
    """Test complete workflow from CLI to file renaming."""
    
    def setup_method(self):
        """Create a temporary directory for each test."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
    
    def teardown_method(self):
        """Clean up temporary directory after each test."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def create_test_files(self, filenames):
        """Helper to create test files in the temporary directory."""
        for filename in filenames:
            file_path = self.test_path / filename
            file_path.touch()
        return [str(self.test_path / f) for f in filenames]
    
    def get_files_in_dir(self):
        """Get list of filenames in test directory."""
        return sorted([f.name for f in self.test_path.iterdir() if f.is_file()])
    
    def test_basic_prefix_rename(self):
        """Test basic prefix addition through CLI."""
        # Create test files
        self.create_test_files(['file1.txt', 'file2.txt', 'file3.txt'])
        
        # Run CLI with prefix (no dry-run)
        exit_code = main([self.test_dir, '--prefix', 'test', '--no-dry-run'])
        
        # Verify exit code
        assert exit_code == 0
        
        # Verify files were renamed
        files = self.get_files_in_dir()
        assert 'test-01-file1.txt' in files
        assert 'test-02-file2.txt' in files
        assert 'test-03-file3.txt' in files
    
    def test_prefix_and_suffix_rename(self):
        """Test prefix and suffix combination."""
        # Create test files
        self.create_test_files(['doc1.pdf', 'doc2.pdf'])
        
        # Run CLI with prefix and suffix
        exit_code = main([
            self.test_dir,
            '--prefix', 'report',
            '--suffix', 'final',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify files were renamed
        files = self.get_files_in_dir()
        assert 'report-01-doc1-final.pdf' in files
        assert 'report-02-doc2-final.pdf' in files
    
    def test_custom_numbering(self):
        """Test custom start number and padding."""
        # Create test files
        self.create_test_files(['a.cpp', 'b.cpp', 'c.cpp'])
        
        # Run CLI with custom numbering
        exit_code = main([
            self.test_dir,
            '--prefix', 'solution',
            '--start-number', '10',
            '--padding', '3',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify files were renamed with correct numbering
        files = self.get_files_in_dir()
        assert 'solution-010-a.cpp' in files
        assert 'solution-011-b.cpp' in files
        assert 'solution-012-c.cpp' in files
    
    def test_extension_filter(self):
        """Test filtering by file extension."""
        # Create mixed file types
        self.create_test_files(['file1.txt', 'file2.cpp', 'file3.txt', 'file4.py'])
        
        # Run CLI with extension filter
        exit_code = main([
            self.test_dir,
            '--prefix', 'text',
            '--extension-filter', '.txt',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify only .txt files were renamed
        files = self.get_files_in_dir()
        assert 'text-01-file1.txt' in files
        assert 'text-02-file3.txt' in files
        assert 'file2.cpp' in files  # Unchanged
        assert 'file4.py' in files   # Unchanged
    
    def test_pattern_filter(self):
        """Test filtering by filename pattern."""
        # Create files with different patterns
        self.create_test_files(['test_a.py', 'test_b.py', 'main.py', 'util.py'])
        
        # Run CLI with pattern filter
        exit_code = main([
            self.test_dir,
            '--prefix', 'unittest',
            '--pattern-filter', 'test_*',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify only test_* files were renamed
        files = self.get_files_in_dir()
        assert 'unittest-01-test_a.py' in files
        assert 'unittest-02-test_b.py' in files
        assert 'main.py' in files  # Unchanged
        assert 'util.py' in files  # Unchanged
    
    def test_combined_filters(self):
        """Test combining extension and pattern filters."""
        # Create various files
        self.create_test_files([
            'test_1.cpp', 'test_2.cpp', 'test_3.py',
            'main.cpp', 'util.py'
        ])
        
        # Run CLI with both filters
        exit_code = main([
            self.test_dir,
            '--prefix', 'filtered',
            '--extension-filter', '.cpp',
            '--pattern-filter', 'test_*',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify only test_*.cpp files were renamed
        files = self.get_files_in_dir()
        assert 'filtered-01-test_1.cpp' in files
        assert 'filtered-02-test_2.cpp' in files
        assert 'test_3.py' in files   # Wrong extension
        assert 'main.cpp' in files    # Wrong pattern
        assert 'util.py' in files     # Both wrong
    
    def test_dry_run_mode(self):
        """Test that dry-run mode doesn't modify files."""
        # Create test files
        original_files = ['file1.txt', 'file2.txt']
        self.create_test_files(original_files)
        
        # Run CLI in dry-run mode (default)
        exit_code = main([self.test_dir, '--prefix', 'test'])
        
        assert exit_code == 0
        
        # Verify files were NOT renamed
        files = self.get_files_in_dir()
        assert files == sorted(original_files)
    
    def test_collision_resolution(self):
        """Test that name collisions are resolved."""
        # Create files that will collide after renaming
        self.create_test_files(['a.txt', 'a.txt.bak'])
        
        # Rename without original names (just prefix)
        config = Config(
            source_directory=self.test_dir,
            prefix='file',
            start_number=1,
            number_padding=2,
            dry_run=False
        )
        
        renamer = FileRenamer(config)
        results = renamer.rename_files(dry_run=False)
        
        # Verify all operations succeeded
        assert results.successful == 2
        assert results.failed == 0
        
        # Verify unique names were generated
        files = self.get_files_in_dir()
        assert len(files) == 2
        assert len(set(files)) == 2  # All unique
    
    def test_error_handling_permission_denied(self):
        """Test handling of permission errors."""
        # Create a test file
        test_file = self.test_path / 'readonly.txt'
        test_file.touch()
        
        # Make file read-only (simulate permission issue)
        # Note: This test may behave differently on Windows
        if sys.platform != 'win32':
            os.chmod(test_file, 0o444)
            
            # Try to rename (will fail due to directory permissions needed)
            # Make directory read-only too
            os.chmod(self.test_dir, 0o555)
            
            exit_code = main([
                self.test_dir,
                '--prefix', 'test',
                '--no-dry-run'
            ])
            
            # Restore permissions for cleanup
            os.chmod(self.test_dir, 0o755)
            os.chmod(test_file, 0o644)
            
            # Should have non-zero exit code due to errors
            assert exit_code == 1
    
    def test_empty_directory(self):
        """Test handling of empty directory."""
        # Don't create any files
        
        exit_code = main([self.test_dir, '--prefix', 'test', '--no-dry-run'])
        
        # Should succeed with no files processed
        assert exit_code == 0
    
    def test_no_matching_files(self):
        """Test when filters match no files."""
        # Create files that won't match filter
        self.create_test_files(['file1.txt', 'file2.txt'])
        
        exit_code = main([
            self.test_dir,
            '--prefix', 'test',
            '--extension-filter', '.cpp',
            '--no-dry-run'
        ])
        
        # Should succeed with no files processed
        assert exit_code == 0
        
        # Verify files unchanged
        files = self.get_files_in_dir()
        assert 'file1.txt' in files
        assert 'file2.txt' in files
    
    def test_files_without_extension(self):
        """Test renaming files without extensions."""
        # Create files without extensions
        self.create_test_files(['README', 'LICENSE', 'Makefile'])
        
        exit_code = main([
            self.test_dir,
            '--prefix', 'doc',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify files were renamed (files are sorted alphabetically)
        files = self.get_files_in_dir()
        assert 'doc-01-LICENSE' in files
        assert 'doc-02-Makefile' in files
        assert 'doc-03-README' in files
    
    def test_suffix_without_extension(self):
        """Test adding suffix to files without extensions."""
        # Create files without extensions
        self.create_test_files(['file1', 'file2'])
        
        exit_code = main([
            self.test_dir,
            '--suffix', 'backup',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify suffix was added (numbering is applied by default)
        files = self.get_files_in_dir()
        assert '01-file1-backup' in files
        assert '02-file2-backup' in files


class TestCLIArgumentParsing:
    """Test CLI argument parsing and validation."""
    
    def test_parse_valid_arguments(self):
        """Test parsing valid argument combinations."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = parse_arguments([
                tmpdir,
                '--prefix', 'test',
                '--suffix', 'backup',
                '--start-number', '5',
                '--padding', '3',
                '--extension-filter', '.txt',
                '--pattern-filter', '*.py',
                '--no-dry-run'
            ])
            
            assert config.source_directory == tmpdir
            assert config.prefix == 'test'
            assert config.suffix == 'backup'
            assert config.start_number == 5
            assert config.number_padding == 3
            assert config.extension_filter == '.txt'
            assert config.pattern_filter == '*.py'
            assert config.dry_run is False
    
    def test_parse_minimal_arguments(self):
        """Test parsing with only required arguments."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = parse_arguments([tmpdir])
            
            assert config.source_directory == tmpdir
            assert config.prefix is None
            assert config.suffix is None
            assert config.start_number == 1
            assert config.number_padding == 2
            assert config.dry_run is True  # Default
    
    def test_invalid_directory(self):
        """Test error handling for non-existent directory."""
        with pytest.raises(SystemExit):
            parse_arguments(['/nonexistent/directory/path'])
    
    def test_negative_padding(self):
        """Test error handling for negative padding."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with pytest.raises(SystemExit):
                parse_arguments([tmpdir, '--padding', '-1'])


class TestCrossPlatformCompatibility:
    """Test cross-platform compatibility."""
    
    def setup_method(self):
        """Create a temporary directory for each test."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
    
    def teardown_method(self):
        """Clean up temporary directory after each test."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def create_test_files(self, filenames):
        """Helper to create test files."""
        for filename in filenames:
            (self.test_path / filename).touch()
    
    def test_path_handling(self):
        """Test that paths are handled correctly across platforms."""
        # Create test files
        self.create_test_files(['test.txt'])
        
        # Use Path object for cross-platform compatibility
        config = Config(
            source_directory=str(self.test_path),
            prefix='renamed',
            dry_run=False
        )
        
        renamer = FileRenamer(config)
        results = renamer.rename_files(dry_run=False)
        
        assert results.successful == 1
        assert results.failed == 0
    
    def test_case_sensitivity(self):
        """Test handling of case-sensitive vs case-insensitive filesystems."""
        # Create test files
        self.create_test_files(['File.txt', 'file.txt'])
        
        # Count how many files were actually created
        # (case-insensitive filesystems will only have one)
        actual_files = list(self.test_path.iterdir())
        
        config = Config(
            source_directory=str(self.test_path),
            prefix='test',
            dry_run=False
        )
        
        renamer = FileRenamer(config)
        results = renamer.rename_files(dry_run=False)
        
        # Should handle whatever the filesystem supports
        assert results.successful == len(actual_files)
        assert results.failed == 0


class TestComplexScenarios:
    """Test complex real-world scenarios."""
    
    def setup_method(self):
        """Create a temporary directory for each test."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
    
    def teardown_method(self):
        """Clean up temporary directory after each test."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def create_test_files(self, filenames):
        """Helper to create test files."""
        for filename in filenames:
            (self.test_path / filename).touch()
    
    def get_files_in_dir(self):
        """Get list of filenames in test directory."""
        return sorted([f.name for f in self.test_path.iterdir() if f.is_file()])
    
    def test_large_file_set(self):
        """Test renaming a large number of files."""
        # Create 100 files
        filenames = [f'file{i}.txt' for i in range(100)]
        self.create_test_files(filenames)
        
        exit_code = main([
            self.test_dir,
            '--prefix', 'doc',
            '--padding', '3',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify all files were renamed
        files = self.get_files_in_dir()
        assert len(files) == 100
        
        # Check that all files have the prefix and proper padding
        assert all(f.startswith('doc-') for f in files)
        assert 'doc-001-file0.txt' in files
        assert 'doc-100-file99.txt' in files
        # Verify padding is working (3 digits)
        assert any('doc-001-' in f for f in files)
        assert any('doc-100-' in f for f in files)
    
    def test_mixed_extensions(self):
        """Test renaming files with various extensions."""
        # Create files with different extensions
        self.create_test_files([
            'document.pdf', 'image.jpg', 'script.py',
            'data.json', 'style.css', 'page.html'
        ])
        
        exit_code = main([
            self.test_dir,
            '--prefix', 'project',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify all extensions preserved
        files = self.get_files_in_dir()
        assert any(f.endswith('.pdf') for f in files)
        assert any(f.endswith('.jpg') for f in files)
        assert any(f.endswith('.py') for f in files)
        assert any(f.endswith('.json') for f in files)
        assert any(f.endswith('.css') for f in files)
        assert any(f.endswith('.html') for f in files)
    
    def test_special_characters_in_filenames(self):
        """Test handling files with special characters."""
        # Create files with various special characters
        self.create_test_files([
            'file (1).txt',
            'file [2].txt',
            'file-3.txt',
            'file_4.txt'
        ])
        
        exit_code = main([
            self.test_dir,
            '--prefix', 'clean',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify files were renamed successfully
        files = self.get_files_in_dir()
        assert len(files) == 4
    
    def test_sequential_operations(self):
        """Test running multiple rename operations sequentially."""
        # Create initial files
        self.create_test_files(['a.txt', 'b.txt', 'c.txt'])
        
        # First rename: add prefix
        exit_code1 = main([
            self.test_dir,
            '--prefix', 'step1',
            '--no-dry-run'
        ])
        assert exit_code1 == 0
        
        # Second rename: add suffix to already renamed files
        exit_code2 = main([
            self.test_dir,
            '--suffix', 'final',
            '--no-dry-run'
        ])
        assert exit_code2 == 0
        
        # Verify final state
        files = self.get_files_in_dir()
        assert len(files) == 3
        # Files should have both transformations
        assert all('final' in f for f in files)
    
    def test_photographer_workflow(self):
        """Test a realistic photographer workflow scenario."""
        # Simulate camera-generated filenames
        self.create_test_files([
            'DSC_0001.jpg', 'DSC_0002.jpg', 'DSC_0003.jpg',
            'DSC_0004.jpg', 'DSC_0005.jpg'
        ])
        
        # Rename with event prefix
        exit_code = main([
            self.test_dir,
            '--prefix', 'wedding-2024',
            '--start-number', '1',
            '--padding', '3',
            '--extension-filter', '.jpg',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify photographer-friendly names
        files = self.get_files_in_dir()
        assert 'wedding-2024-001-DSC_0001.jpg' in files
        assert 'wedding-2024-005-DSC_0005.jpg' in files
    
    def test_student_assignment_workflow(self):
        """Test a realistic student assignment workflow."""
        # Simulate assignment files
        self.create_test_files([
            'problem1.cpp', 'problem2.cpp', 'problem3.cpp',
            'test1.cpp', 'test2.cpp'
        ])
        
        # Rename only problem files
        exit_code = main([
            self.test_dir,
            '--prefix', 'hw3',
            '--pattern-filter', 'problem*',
            '--extension-filter', '.cpp',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify only problem files renamed
        files = self.get_files_in_dir()
        assert 'hw3-01-problem1.cpp' in files
        assert 'hw3-02-problem2.cpp' in files
        assert 'hw3-03-problem3.cpp' in files
        assert 'test1.cpp' in files  # Unchanged
        assert 'test2.cpp' in files  # Unchanged
    
    def test_padding_overflow(self):
        """Test that padding expands when numbers exceed width."""
        # Create files that will exceed padding
        self.create_test_files([f'file{i}.txt' for i in range(15)])
        
        exit_code = main([
            self.test_dir,
            '--prefix', 'doc',
            '--padding', '1',  # Only 1 digit padding
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify numbers expand beyond padding
        files = self.get_files_in_dir()
        assert any('doc-10-' in f for f in files)  # 2 digits even with padding=1
        assert any('doc-15-' in f for f in files)
    
    def test_only_suffix_no_prefix(self):
        """Test using only suffix without prefix."""
        self.create_test_files(['report.pdf', 'summary.pdf'])
        
        exit_code = main([
            self.test_dir,
            '--suffix', 'v2',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        files = self.get_files_in_dir()
        assert '01-report-v2.pdf' in files
        assert '02-summary-v2.pdf' in files
    
    def test_multiple_dots_in_filename(self):
        """Test files with multiple dots in name."""
        self.create_test_files([
            'my.file.name.txt',
            'another.file.name.pdf'
        ])
        
        exit_code = main([
            self.test_dir,
            '--prefix', 'doc',
            '--no-dry-run'
        ])
        
        assert exit_code == 0
        
        # Verify only last extension is preserved
        files = self.get_files_in_dir()
        assert any(f.endswith('.txt') for f in files)
        assert any(f.endswith('.pdf') for f in files)
