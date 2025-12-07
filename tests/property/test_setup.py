"""Property-based test setup verification."""

from hypothesis import given, strategies as st
from src.models import Config


@given(st.text(min_size=1))
def test_config_accepts_any_directory_string(directory):
    """Verify that Config can be created with any non-empty directory string."""
    config = Config(source_directory=directory)
    assert config.source_directory == directory


@given(
    st.integers(min_value=0, max_value=1000),
    st.integers(min_value=0, max_value=10)
)
def test_config_accepts_valid_number_parameters(start_number, padding):
    """Verify that Config accepts valid number parameters."""
    config = Config(
        source_directory="/test",
        start_number=start_number,
        number_padding=padding
    )
    assert config.start_number == start_number
    assert config.number_padding == padding
