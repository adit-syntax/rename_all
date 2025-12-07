"""Property-based tests for pattern processing."""

from hypothesis import given, strategies as st, assume
from src.pattern import PatternProcessor


# Helper strategy for generating filenames with extensions
@st.composite
def filename_with_extension(draw):
    """Generate a filename with an extension."""
    name = draw(st.text(min_size=1, max_size=30, alphabet=st.characters(blacklist_characters='./\\')))
    ext = draw(st.sampled_from(['txt', 'py', 'cpp', 'jpg', 'pdf', 'doc', 'md']))
    return f"{name}.{ext}"


# Feature: bulk-file-renamer, Property 2: Extension preservation
# Validates: Requirements 1.2
@given(
    filename_with_extension(),
    st.text(min_size=0, max_size=20, alphabet=st.characters(blacklist_characters='./\\')),
    st.text(min_size=0, max_size=20, alphabet=st.characters(blacklist_characters='./\\')),
    st.integers(min_value=1, max_value=9999),
    st.integers(min_value=1, max_value=5)
)
def test_extension_preservation(filename, prefix, suffix, number, padding):
    """
    For any filename with an extension and any renaming pattern,
    the file extension should remain unchanged after the rename operation.
    """
    processor = PatternProcessor()
    
    # Get the original extension
    _, original_extension = processor.split_name_extension(filename)
    
    # Apply pattern
    new_name = processor.apply_pattern(
        original_name=filename,
        prefix=prefix if prefix else None,
        suffix=suffix if suffix else None,
        number=number,
        padding=padding
    )
    
    # Get the new extension
    _, new_extension = processor.split_name_extension(new_name)
    
    # Extension should be preserved
    assert new_extension == original_extension, \
        f"Extension changed from '{original_extension}' to '{new_extension}'"



# Feature: bulk-file-renamer, Property 8: Complete format composition
# Validates: Requirements 3.1, 3.2, 3.4
@given(
    filename_with_extension(),
    st.text(min_size=1, max_size=20, alphabet=st.characters(blacklist_characters='./\\')),
    st.text(min_size=1, max_size=20, alphabet=st.characters(blacklist_characters='./\\')),
)
def test_complete_format_composition(filename, prefix, suffix):
    """
    For any filename with prefix, suffix, and extension specified,
    the resulting format should be "prefix-name-suffix.extension" with all components in correct positions.
    """
    processor = PatternProcessor()
    
    # Get the original name and extension
    original_name, original_extension = processor.split_name_extension(filename)
    
    # Apply pattern with prefix and suffix
    new_name = processor.apply_pattern(
        original_name=filename,
        prefix=prefix,
        suffix=suffix,
        number=None,
        padding=2
    )
    
    # Verify the format: should contain prefix, original name, suffix, and extension
    # The format should be: prefix-originalname-suffix.extension
    expected = f"{prefix}-{original_name}-{suffix}{original_extension}"
    
    assert new_name == expected, \
        f"Expected '{expected}' but got '{new_name}'"



# Feature: bulk-file-renamer, Property 12: Number padding format
# Validates: Requirements 7.2, 7.3
@given(
    st.integers(min_value=1, max_value=999999),
    st.integers(min_value=1, max_value=6)
)
def test_number_padding_format(number, padding):
    """
    For any number and specified padding width W,
    the formatted number should have at least W digits with leading zeros,
    and should never truncate digits when the number exceeds W digits.
    """
    processor = PatternProcessor()
    
    formatted = processor.format_number(number, padding)
    
    # Should have at least padding digits
    assert len(formatted) >= padding, \
        f"Formatted number '{formatted}' has {len(formatted)} digits, expected at least {padding}"
    
    # Should be the correct number (no truncation)
    assert int(formatted) == number, \
        f"Formatted number '{formatted}' doesn't match original {number}"
    
    # If number has fewer digits than padding, should have leading zeros
    num_str = str(number)
    if len(num_str) < padding:
        assert formatted.startswith('0'), \
            f"Number {number} with padding {padding} should have leading zeros, got '{formatted}'"
        assert len(formatted) == padding, \
            f"Number {number} with padding {padding} should be exactly {padding} digits, got {len(formatted)}"



# Feature: bulk-file-renamer, Property 6: Prefix-number-name format
# Validates: Requirements 2.1, 2.2
@given(
    filename_with_extension(),
    st.text(min_size=1, max_size=20, alphabet=st.characters(blacklist_characters='./\\')),
    st.integers(min_value=1, max_value=9999),
    st.integers(min_value=1, max_value=5)
)
def test_prefix_number_name_format(filename, prefix, number, padding):
    """
    For any filename with both prefix and numbering specified,
    the resulting name should follow the format "prefix-number-originalname" with proper separators.
    """
    processor = PatternProcessor()
    
    # Get the original name and extension
    original_name, original_extension = processor.split_name_extension(filename)
    
    # Apply pattern with prefix and number
    new_name = processor.apply_pattern(
        original_name=filename,
        prefix=prefix,
        suffix=None,
        number=number,
        padding=padding
    )
    
    # Format the expected number
    formatted_number = processor.format_number(number, padding)
    
    # Expected format: prefix-number-originalname.extension
    expected = f"{prefix}-{formatted_number}-{original_name}{original_extension}"
    
    assert new_name == expected, \
        f"Expected '{expected}' but got '{new_name}'"



# Feature: bulk-file-renamer, Property 7: Filename sanitization safety
# Validates: Requirements 2.3
@given(st.text(min_size=0, max_size=100))
def test_filename_sanitization_safety(filename):
    """
    For any string containing filesystem-unsafe characters,
    the sanitization function should produce a valid filesystem-safe string
    that can be used as a filename.
    """
    from src.pattern import sanitize_filename
    
    sanitized = sanitize_filename(filename)
    
    # Define unsafe characters that should not appear in the result
    unsafe_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
    
    # Verify no unsafe characters remain
    for char in unsafe_chars:
        assert char not in sanitized, \
            f"Unsafe character '{char}' found in sanitized filename '{sanitized}'"
    
    # Verify the result is not None
    assert sanitized is not None, "Sanitized filename should not be None"
    
    # Verify the result is a string
    assert isinstance(sanitized, str), "Sanitized filename should be a string"
    
    # If input was non-empty, output should be non-empty
    # (even if all chars were special, we should get a default)
    if filename:
        assert sanitized, f"Non-empty input '{filename}' produced empty output"
