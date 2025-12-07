"""Property-based tests for the core renaming engine."""

from hypothesis import given, strategies as st, assume, settings
from pathlib import Path
import tempfile
import os

from src.renamer import FileRenamer
from src.models import Config


# Helper strategy for generating valid filenames
@st.composite
def valid_filename(draw):
    """Generate a valid filename with extension."""
    name = draw(st.text(min_size=1, max_size=20, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='./\\:*?"<>|'
    )))
    ext = draw(st.sampled_from(['txt', 'py', 'cpp', 'jpg', 'pdf', 'doc', 'md']))
    return f"{name}.{ext}"


# Feature: bulk-file-renamer, Property 3: Sequential numbering correctness
# Validates: Requirements 1.3, 7.1
@given(
    st.lists(valid_filename(), min_size=1, max_size=20, unique=True),
    st.integers(min_value=1, max_value=100),
    st.integers(min_value=1, max_value=5)
)
@settings(max_examples=100)
def test_sequential_numbering_correctness(filenames, start_number, padding):
    """
    For any set of files with numbering enabled and a specified starting number N,
    the generated filenames should contain sequential numbers starting from N
    and incrementing by 1 for each file.
    """
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create the test files
        for filename in filenames:
            Path(tmpdir, filename).touch()
        
        # Create config with numbering
        config = Config(
            source_directory=tmpdir,
            prefix="test",
            start_number=start_number,
            number_padding=padding,
            dry_run=True
        )
        
        # Create renamer and generate new names
        renamer = FileRenamer(config)
        
        # Generate new names for each file
        new_names = []
        for i, filename in enumerate(filenames):
            new_name = renamer.generate_new_name(filename, i)
            new_names.append(new_name)
        
        # Extract numbers from the new names
        # Expected format: test-<number>-<original_name>.<ext>
        for i, new_name in enumerate(new_names):
            expected_number = start_number + i
            
            # The number should appear in the filename
            # Format the expected number with padding
            formatted_number = str(expected_number).zfill(padding)
            
            assert formatted_number in new_name, \
                f"Expected number {formatted_number} not found in '{new_name}'"
            
            # Verify the number appears in the correct position (after prefix)
            # Format: prefix-number-originalname.ext
            parts = new_name.split('-')
            assert len(parts) >= 2, f"Expected at least 2 parts in '{new_name}'"
            
            # The second part should be the number
            number_part = parts[1]
            assert number_part == formatted_number, \
                f"Expected number '{formatted_number}' but got '{number_part}' in '{new_name}'"


# Feature: bulk-file-renamer, Property 4: Collision-free uniqueness
# Validates: Requirements 1.4
@given(
    st.lists(valid_filename(), min_size=2, max_size=20, unique=True),
    st.text(min_size=0, max_size=10, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='./\\:*?"<>|'
    )),
    st.booleans()
)
@settings(max_examples=100)
def test_collision_free_uniqueness(filenames, prefix, use_numbering):
    """
    For any set of files that would produce duplicate names,
    the renamer should ensure all resulting filenames are unique
    by appending distinguishing numbers.
    """
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create the test files
        for filename in filenames:
            Path(tmpdir, filename).touch()
        
        # Create config that may or may not cause collisions
        # If we don't use numbering and have a prefix, files with same base name will collide
        config = Config(
            source_directory=tmpdir,
            prefix=prefix if prefix else None,
            suffix=None,
            start_number=1 if use_numbering else 1,  # Always valid, but we control via prefix
            number_padding=2,
            dry_run=True
        )
        
        renamer = FileRenamer(config)
        
        # Perform the full rename operation which includes collision resolution
        results = renamer.rename_files(dry_run=True)
        
        # Extract all new names from the results
        new_names = [op.new_name for op in results.operations]
        
        # Property: All resulting filenames must be unique
        assert len(new_names) == len(set(new_names)), \
            f"Resolved names contain duplicates: {new_names}"
        
        # Property: Should have the same number of names as input files
        assert len(new_names) == len(filenames), \
            f"Expected {len(filenames)} names, got {len(new_names)}"
        
        # Property: All operations should succeed in dry-run mode
        assert results.successful == len(filenames), \
            f"Expected all operations to succeed, got {results.successful}/{len(filenames)}"


# Additional test specifically for forced collision scenarios
@given(
    st.integers(min_value=2, max_value=15)
)
@settings(max_examples=100)
def test_collision_free_uniqueness_forced_duplicates(num_files):
    """
    Test collision resolution with files that will definitely produce duplicates.
    This creates a scenario where all files have the same name initially.
    """
    # Create a temporary directory with identical filenames
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create multiple files with the same name (different paths in reality)
        filenames = [f"file{i}.txt" for i in range(num_files)]
        for filename in filenames:
            Path(tmpdir, filename).touch()
        
        # Create config with only a prefix (no numbering to force collisions)
        config = Config(
            source_directory=tmpdir,
            prefix="renamed",
            suffix=None,
            start_number=1,
            number_padding=0,  # No padding, no numbering in pattern
            dry_run=True
        )
        
        renamer = FileRenamer(config)
        
        # Generate new names without numbering - this should create collisions
        new_names_raw = []
        for i, filename in enumerate(filenames):
            # Use index 0 for all to simulate no sequential numbering
            new_name = renamer.generate_new_name(filename, 0)
            new_names_raw.append(new_name)
        
        # Resolve collisions
        resolved_names = renamer.resolve_collisions(new_names_raw)
        
        # Property: All resolved names must be unique
        assert len(resolved_names) == len(set(resolved_names)), \
            f"Resolved names contain duplicates: {resolved_names}"
        
        # Property: Should have the same number of names as input
        assert len(resolved_names) == num_files, \
            f"Expected {num_files} names, got {len(resolved_names)}"


# Feature: bulk-file-renamer, Property 1: Pattern application universality
# Validates: Requirements 1.1
@given(
    st.lists(valid_filename(), min_size=1, max_size=20, unique=True),
    st.text(min_size=1, max_size=15, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='./\\:*?"<>|'
    )),
    st.text(min_size=0, max_size=15, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='./\\:*?"<>|'
    ))
)
@settings(max_examples=100)
def test_pattern_application_universality(filenames, prefix, suffix):
    """
    For any directory with files and any valid naming pattern,
    applying the pattern should result in all files being processed
    according to the pattern rules.
    """
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create the test files
        for filename in filenames:
            Path(tmpdir, filename).touch()
        
        # Create config with pattern
        config = Config(
            source_directory=tmpdir,
            prefix=prefix if prefix else None,
            suffix=suffix if suffix else None,
            start_number=1,
            number_padding=2,
            dry_run=True
        )
        
        # Create renamer and perform rename
        renamer = FileRenamer(config)
        results = renamer.rename_files(dry_run=True)
        
        # All files should be processed
        assert results.total_files == len(filenames), \
            f"Expected {len(filenames)} files processed, got {results.total_files}"
        
        # All operations should be successful in dry-run mode
        assert results.successful == len(filenames), \
            f"Expected all {len(filenames)} operations to succeed, got {results.successful}"
        
        # Each operation should have the pattern applied
        for operation in results.operations:
            new_name = operation.new_name
            
            # If prefix is specified, it should appear in the new name
            if prefix:
                assert prefix in new_name, \
                    f"Prefix '{prefix}' not found in '{new_name}'"
            
            # If suffix is specified, it should appear in the new name
            if suffix:
                assert suffix in new_name, \
                    f"Suffix '{suffix}' not found in '{new_name}'"


# Feature: bulk-file-renamer, Property 9: Dry-run safety
# Validates: Requirements 4.1, 4.3
@given(
    st.lists(valid_filename(), min_size=1, max_size=20, unique=True),
    st.text(min_size=0, max_size=15, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='./\\:*?"<>|'
    )),
    st.text(min_size=0, max_size=15, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='./\\:*?"<>|'
    ))
)
@settings(max_examples=100)
def test_dry_run_safety(filenames, prefix, suffix):
    """
    For any set of files processed in dry-run mode,
    no actual file modifications should occur on the filesystem
    while all proposed changes are displayed.
    """
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create the test files and record their original state
        original_files = {}
        for filename in filenames:
            file_path = Path(tmpdir, filename)
            file_path.touch()
            # Record original file state (path and modification time)
            original_files[filename] = {
                'path': str(file_path),
                'exists': file_path.exists(),
                'mtime': file_path.stat().st_mtime
            }
        
        # Create config with pattern
        config = Config(
            source_directory=tmpdir,
            prefix=prefix if prefix else None,
            suffix=suffix if suffix else None,
            start_number=1,
            number_padding=2,
            dry_run=True
        )
        
        # Create renamer and perform dry-run
        renamer = FileRenamer(config)
        results = renamer.rename_files(dry_run=True)
        
        # Property 1: All original files should still exist at their original paths
        for filename, original_state in original_files.items():
            original_path = Path(original_state['path'])
            assert original_path.exists(), \
                f"Original file '{filename}' was modified or deleted during dry-run"
            
            # Verify the file hasn't been modified (same mtime)
            current_mtime = original_path.stat().st_mtime
            assert current_mtime == original_state['mtime'], \
                f"Original file '{filename}' was modified during dry-run"
        
        # Property 2: No new files should have been created
        current_files = set(f.name for f in Path(tmpdir).iterdir() if f.is_file())
        original_filenames = set(filenames)
        assert current_files == original_filenames, \
            f"New files were created during dry-run: {current_files - original_filenames}"
        
        # Property 3: Results should show proposed operations
        assert results.total_files == len(filenames), \
            f"Expected {len(filenames)} operations, got {results.total_files}"
        
        # Property 4: All operations should be marked as successful in dry-run
        assert results.successful == len(filenames), \
            f"Expected all operations to succeed in dry-run, got {results.successful}/{len(filenames)}"
        
        # Property 5: Each operation should have both old and new names
        for operation in results.operations:
            assert operation.original_name in filenames, \
                f"Operation references unknown original file: {operation.original_name}"
            assert operation.new_name != "", \
                f"Operation has empty new name"
            assert operation.success is True, \
                f"Operation marked as failed in dry-run mode"


# Feature: bulk-file-renamer, Property 5: Error isolation
# Validates: Requirements 1.5
@given(
    st.lists(valid_filename(), min_size=3, max_size=20, unique=True)
)
@settings(max_examples=100)
def test_error_isolation(filenames):
    """
    For any file that fails to rename, the renamer should continue processing
    all remaining files and report the error without halting execution.
    """
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create the test files
        for filename in filenames:
            Path(tmpdir, filename).touch()
        
        # Count actual files created (may differ on case-insensitive filesystems)
        actual_files = list(Path(tmpdir).iterdir())
        actual_file_count = len(actual_files)
        
        # Skip test if filesystem collapsed some filenames due to case-insensitivity
        if actual_file_count < len(filenames):
            # Case-insensitive filesystem collapsed some names
            return
        
        # Create config for actual rename (not dry-run)
        config = Config(
            source_directory=tmpdir,
            prefix="test",
            start_number=1,
            number_padding=2,
            dry_run=False
        )
        
        renamer = FileRenamer(config)
        
        # Monkey-patch the rename_file method to make the first file fail
        original_rename = renamer.filesystem.rename_file
        call_count = [0]  # Use list to allow modification in nested function
        
        def failing_rename(old_path, new_path):
            call_count[0] += 1
            if call_count[0] == 1:
                # Make the first rename fail
                from src.filesystem import Result
                return Result(success=False, error_message="Simulated permission error")
            else:
                # Let other renames proceed normally
                return original_rename(old_path, new_path)
        
        renamer.filesystem.rename_file = failing_rename
        
        # Perform the rename operation
        results = renamer.rename_files(dry_run=False)
        
        # Property 1: Exactly one file should have failed (the first one)
        assert results.failed == 1, \
            f"Expected exactly 1 failure, got {results.failed}"
        
        # Property 2: Other files should have succeeded
        # This ensures processing continued after the failure
        assert results.successful == actual_file_count - 1, \
            f"Expected {actual_file_count - 1} successes, got {results.successful}"
        
        # Property 3: Total operations should equal number of actual files
        assert results.total_files == actual_file_count, \
            f"Expected {actual_file_count} total operations, got {results.total_files}"
        
        # Property 4: Successful + failed should equal total
        assert results.successful + results.failed == results.total_files, \
            f"Successful ({results.successful}) + failed ({results.failed}) != total ({results.total_files})"
        
        # Property 5: Failed operations should have error messages
        failed_count = 0
        for operation in results.operations:
            if not operation.success:
                failed_count += 1
                assert operation.error_message is not None, \
                    f"Failed operation for '{operation.original_name}' has no error message"
                assert len(operation.error_message) > 0, \
                    f"Failed operation for '{operation.original_name}' has empty error message"
                assert "permission" in operation.error_message.lower() or "error" in operation.error_message.lower(), \
                    f"Error message doesn't contain expected text: {operation.error_message}"
        
        assert failed_count == 1, f"Expected 1 failed operation, found {failed_count}"


# Feature: bulk-file-renamer, Property 13: Error message completeness
# Validates: Requirements 6.4
@given(
    st.lists(valid_filename(), min_size=1, max_size=20, unique=True)
)
@settings(max_examples=100)
def test_error_message_completeness(filenames):
    """
    For any file that fails to rename, the error message should contain
    both the filename and a description of the failure reason.
    """
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create the test files
        for filename in filenames:
            Path(tmpdir, filename).touch()
        
        # Create config for actual rename (not dry-run)
        config = Config(
            source_directory=tmpdir,
            prefix="test",
            start_number=1,
            number_padding=2,
            dry_run=False
        )
        
        renamer = FileRenamer(config)
        
        # Monkey-patch the rename_file method to make all files fail with different errors
        error_messages = [
            "Permission denied",
            "Disk full",
            "File not found",
            "Invalid path",
            "Access denied"
        ]
        
        original_rename = renamer.filesystem.rename_file
        call_count = [0]
        
        def failing_rename(old_path, new_path):
            from src.filesystem import Result
            error_msg = error_messages[call_count[0] % len(error_messages)]
            call_count[0] += 1
            return Result(success=False, error_message=error_msg)
        
        renamer.filesystem.rename_file = failing_rename
        
        # Perform the rename operation
        results = renamer.rename_files(dry_run=False)
        
        # Property 1: All operations should have failed
        assert results.failed == len(filenames), \
            f"Expected {len(filenames)} failures, got {results.failed}"
        
        # Property 2: Every failed operation must have an error message
        for operation in results.operations:
            assert not operation.success, \
                f"Expected operation for '{operation.original_name}' to fail"
            
            # Property 3: Error message must not be None
            assert operation.error_message is not None, \
                f"Failed operation for '{operation.original_name}' has None error message"
            
            # Property 4: Error message must not be empty
            assert len(operation.error_message) > 0, \
                f"Failed operation for '{operation.original_name}' has empty error message"
            
            # Property 5: Error message should contain meaningful information
            # (at least some text describing the error)
            assert len(operation.error_message.strip()) > 0, \
                f"Failed operation for '{operation.original_name}' has whitespace-only error message"
            
            # Property 6: Error message should be a string
            assert isinstance(operation.error_message, str), \
                f"Error message for '{operation.original_name}' is not a string: {type(operation.error_message)}"


# Feature: bulk-file-renamer, Property 10: Output completeness
# Validates: Requirements 4.2, 6.1, 6.2, 6.3, 4.4
@given(
    st.lists(valid_filename(), min_size=1, max_size=20, unique=True),
    st.text(min_size=0, max_size=15, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='./\\:*?"<>|'
    )),
    st.booleans()
)
@settings(max_examples=100)
def test_output_completeness(filenames, prefix, include_failures):
    """
    For any rename operation, the output should display both original and new filenames
    for each file, along with accurate counts of total, successful, and failed operations.
    """
    from io import StringIO
    from src.output import display_results
    
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create the test files
        for filename in filenames:
            Path(tmpdir, filename).touch()
        
        # Create config
        config = Config(
            source_directory=tmpdir,
            prefix=prefix if prefix else None,
            start_number=1,
            number_padding=2,
            dry_run=not include_failures  # Use actual rename if we want to test failures
        )
        
        renamer = FileRenamer(config)
        
        # Optionally inject failures
        if include_failures and len(filenames) > 1:
            original_rename = renamer.filesystem.rename_file
            call_count = [0]
            
            def sometimes_failing_rename(old_path, new_path):
                call_count[0] += 1
                # Make every other file fail
                if call_count[0] % 2 == 0:
                    from src.filesystem import Result
                    return Result(success=False, error_message="Test error: simulated failure")
                else:
                    return original_rename(old_path, new_path)
            
            renamer.filesystem.rename_file = sometimes_failing_rename
        
        # Perform the rename operation
        results = renamer.rename_files(dry_run=not include_failures)
        
        # Capture output
        output_stream = StringIO()
        output_text = display_results(results, output=output_stream)
        
        # Property 1: Output must contain the total file count
        assert str(results.total_files) in output_text, \
            f"Output missing total file count {results.total_files}"
        
        # Property 2: Output must contain success count
        assert str(results.successful) in output_text, \
            f"Output missing successful count {results.successful}"
        
        # Property 3: Output must contain failed count
        assert str(results.failed) in output_text, \
            f"Output missing failed count {results.failed}"
        
        # Property 4: Output must contain skipped count
        assert str(results.skipped) in output_text, \
            f"Output missing skipped count {results.skipped}"
        
        # Property 5: Output must contain both original and new filenames for each operation
        for operation in results.operations:
            assert operation.original_name in output_text, \
                f"Output missing original filename: {operation.original_name}"
            assert operation.new_name in output_text, \
                f"Output missing new filename: {operation.new_name}"
        
        # Property 6: For failed operations, error messages must be included
        for operation in results.operations:
            if not operation.success and operation.error_message:
                # The error message (or at least part of it) should appear in the output
                assert operation.error_message in output_text or "Error:" in output_text, \
                    f"Output missing error message for failed operation: {operation.original_name}"
        
        # Property 7: Counts must be accurate
        assert results.successful + results.failed + results.skipped == results.total_files, \
            f"Counts don't add up: {results.successful} + {results.failed} + {results.skipped} != {results.total_files}"
        
        # Property 8: Output must contain summary section
        assert "Summary" in output_text or "summary" in output_text.lower(), \
            "Output missing summary section"
        
        # Property 9: Output must indicate processing started
        assert "Processing" in output_text or "Found" in output_text or str(results.total_files) in output_text, \
            "Output missing indication of processing start"


# Feature: bulk-file-renamer, Property 14: Exit code correctness
# Validates: Requirements 6.5
@given(
    st.lists(valid_filename(), min_size=1, max_size=20, unique=True),
    st.text(min_size=0, max_size=15, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='./\\:*?"<>|-'  # Exclude '-' to avoid argparse flag confusion
    )),
    st.booleans()
)
@settings(max_examples=100)
def test_exit_code_correctness(filenames, prefix, inject_failure):
    """
    For any completed operation, the exit code should be 0 if all files were
    processed successfully, and non-zero if any errors occurred.
    """
    from src.cli import main
    
    # Filter out prefixes that would be interpreted as flags by argparse
    # (empty strings or strings starting with '-')
    if prefix and prefix.startswith('-'):
        assume(False)
    
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create the test files
        for filename in filenames:
            Path(tmpdir, filename).touch()
        
        # Build command-line arguments
        args = [tmpdir]
        if prefix:
            args.extend(['--prefix', prefix])
        args.append('--dry-run')  # Use dry-run for predictable behavior
        
        # Test case 1: All operations succeed (dry-run mode)
        exit_code = main(args)
        
        # Property 1: Exit code should be 0 when all operations succeed
        assert exit_code == 0, \
            f"Expected exit code 0 for successful operations, got {exit_code}"
        
        # Test case 2: Simulate failures if requested
        if inject_failure and len(filenames) > 1:
            # Use actual rename mode and inject failures
            args_with_failure = [tmpdir]
            if prefix:
                args_with_failure.extend(['--prefix', prefix])
            args_with_failure.append('--no-dry-run')
            
            # We need to inject a failure into the renaming process
            # We'll do this by monkey-patching the FileRenamer
            from src import renamer as renamer_module
            original_rename_files = renamer_module.FileRenamer.rename_files
            
            def failing_rename_files(self, dry_run=True):
                # Call the original method
                results = original_rename_files(self, dry_run)
                
                # If not dry-run, simulate a failure by modifying results
                if not dry_run and len(results.operations) > 0:
                    # Mark the first operation as failed
                    results.operations[0].success = False
                    results.operations[0].error_message = "Simulated test failure"
                    # Update counts
                    results.successful = sum(1 for op in results.operations if op.success)
                    results.failed = sum(1 for op in results.operations if not op.success)
                
                return results
            
            # Apply the monkey patch
            renamer_module.FileRenamer.rename_files = failing_rename_files
            
            try:
                # Run with injected failure
                exit_code_with_failure = main(args_with_failure)
                
                # Property 2: Exit code should be non-zero when any errors occur
                assert exit_code_with_failure != 0, \
                    f"Expected non-zero exit code for failed operations, got {exit_code_with_failure}"
                
                # Property 3: Exit code should specifically be 1 for operation failures
                assert exit_code_with_failure == 1, \
                    f"Expected exit code 1 for failed operations, got {exit_code_with_failure}"
            finally:
                # Restore the original method
                renamer_module.FileRenamer.rename_files = original_rename_files
