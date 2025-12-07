"""Data models for the Bulk File Renamer."""

from dataclasses import dataclass
from typing import Optional, List


@dataclass
class Config:
    """Configuration for the file renaming operation."""
    source_directory: str
    prefix: Optional[str] = None
    suffix: Optional[str] = None
    start_number: int = 1
    number_padding: int = 2
    extension_filter: Optional[str] = None
    pattern_filter: Optional[str] = None
    dry_run: bool = True


@dataclass
class FileInfo:
    """Information about a file to be renamed."""
    original_path: str
    original_name: str
    extension: str


@dataclass
class RenameOperation:
    """Details of a single rename operation."""
    original_path: str
    new_path: str
    original_name: str
    new_name: str
    success: bool
    error_message: Optional[str] = None


@dataclass
class RenameResults:
    """Results of a batch rename operation."""
    operations: List[RenameOperation]
    total_files: int
    successful: int
    failed: int
    skipped: int


@dataclass
class FileFilters:
    """Filters for selecting files to rename."""
    extension: Optional[str] = None
    pattern: Optional[str] = None
