"""Property-based tests for filesystem operations."""

import os
import tempfile
from pathlib import Path
from hypothesis import given, strategies as st, assume, settings
from src.filesystem import FileSystem
from src.models import FileFilters


# Helper strategy for generating valid file extensions
@st.composite
def file_extension(draw):
    """Generate a valid file extension."""
    ext = draw(st.sampled_from(['txt', 'py', 'cpp', 'jpg', 'pdf', 'doc', 'md', 'json', 'xml']))
    return f'.{ext}'


# Helper strategy for generating valid filenames
@st.composite
def valid_filename(draw):
    """Generate a valid filename with extension."""
    name = draw(st.text(min_size=1, max_size=20, alphabet=st.characters(
        blacklist_categories=('Cc', 'Cs'),
        blacklist_characters='<>:"/\\|?*'
    )))
    assume(name.strip())  # Ensure name is not just whitespace
    ext = draw(file_extension())
    return name + ext


# Feature: bulk-file-renamer, Property 11: Filter composition correctness
# Validates: Requirements 5.1, 5.2, 5.3
@given(
    st.lists(valid_filename(), min_size=5, max_size=20),
    st.sampled_from(['.txt', '.py', '.cpp', '.jpg', None]),
    st.sampled_from(['test*', '*.txt', 'file*', None])
)
@settings(max_examples=100)
def test_filter_composition_correctness(filenames, extension_filter, pattern_filter):
    """
    For any combination of extension and pattern filters,
    only files matching all specified filter criteria should be processed.
    """
    # Create a temporary directory with test files
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Create test files
        for filename in filenames:
            file_path = temp_path / filename
            file_path.touch()
        
        # Create filesystem instance
        fs = FileSystem()
        
        # Create filters
        filters = FileFilters(
            extension=extension_filter,
            pattern=pattern_filter
        )
        
        # List files with filters
        result_files = fs.list_files(temp_dir, filters)
        result_names = {f.original_name for f in result_files}
        
        # Verify each returned file matches ALL filter criteria
        for file_info in result_files:
            filename = file_info.original_name
            
            # Check extension filter if specified
            if extension_filter is not None:
                ext_filter = extension_filter if extension_filter.startswith('.') else f'.{extension_filter}'
                file_ext = Path(filename).suffix
                assert file_ext.lower() == ext_filter.lower(), \
                    f"File '{filename}' with extension '{file_ext}' doesn't match filter '{ext_filter}'"
            
            # Check pattern filter if specified
            if pattern_filter is not None:
                import re
                # Convert glob to regex
                pattern_regex = pattern_filter.replace('*', '.*').replace('?', '.')
                pattern_regex = f'^{pattern_regex}$'
                assert re.match(pattern_regex, filename), \
                    f"File '{filename}' doesn't match pattern '{pattern_filter}'"
        
        # Verify no files were missed that should match
        for filename in filenames:
            should_match = True
            
            # Check if file should match extension filter
            if extension_filter is not None:
                ext_filter = extension_filter if extension_filter.startswith('.') else f'.{extension_filter}'
                file_ext = Path(filename).suffix
                if file_ext.lower() != ext_filter.lower():
                    should_match = False
            
            # Check if file should match pattern filter
            if pattern_filter is not None and should_match:
                import re
                pattern_regex = pattern_filter.replace('*', '.*').replace('?', '.')
                pattern_regex = f'^{pattern_regex}$'
                if not re.match(pattern_regex, filename):
                    should_match = False
            
            # If file should match, it should be in results
            if should_match:
                assert filename in result_names, \
                    f"File '{filename}' should match filters but was not returned"
            else:
                assert filename not in result_names, \
                    f"File '{filename}' should not match filters but was returned"
