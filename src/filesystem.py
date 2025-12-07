"""File system operations for the Bulk File Renamer."""

import os
import re
from pathlib import Path
from typing import List, Optional, Tuple
from dataclasses import dataclass

from src.models import FileInfo, FileFilters


@dataclass
class Result:
    """Result of a file operation."""
    success: bool
    error_message: Optional[str] = None


class FileSystem:
    """Handles file system operations with error handling."""
    
    def list_files(self, directory: str, filters: FileFilters) -> List[FileInfo]:
        """
        List files in directory matching filters.
        
        Args:
            directory: Path to the directory to scan
            filters: FileFilters object with extension and pattern filters
            
        Returns:
            List of FileInfo objects for matching files
            
        Raises:
            FileNotFoundError: If directory doesn't exist
            PermissionError: If directory is not accessible
        """
        dir_path = Path(directory)
        
        # Validate directory exists
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")
        
        # Validate it's a directory
        if not dir_path.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {directory}")
        
        # Check read permissions
        if not os.access(dir_path, os.R_OK):
            raise PermissionError(f"Permission denied: {directory}")
        
        # Collect all files
        all_files = []
        try:
            for item in dir_path.iterdir():
                if item.is_file():
                    all_files.append(item)
        except PermissionError as e:
            raise PermissionError(f"Permission denied while reading directory: {directory}") from e
        
        # Apply filters
        filtered_files = []
        for file_path in all_files:
            if self._matches_filters(file_path, filters):
                file_info = self._create_file_info(file_path)
                filtered_files.append(file_info)
        
        return filtered_files
    
    def _matches_filters(self, file_path: Path, filters: FileFilters) -> bool:
        """
        Check if a file matches the specified filters.
        
        Args:
            file_path: Path to the file
            filters: FileFilters object with extension and pattern filters
            
        Returns:
            True if file matches all specified filters, False otherwise
        """
        filename = file_path.name
        
        # Check extension filter
        if filters.extension is not None:
            # Normalize extension (ensure it starts with a dot)
            ext_filter = filters.extension if filters.extension.startswith('.') else f'.{filters.extension}'
            file_ext = file_path.suffix
            
            if file_ext.lower() != ext_filter.lower():
                return False
        
        # Check pattern filter
        if filters.pattern is not None:
            # Convert glob pattern to regex
            pattern_regex = self._glob_to_regex(filters.pattern)
            if not re.match(pattern_regex, filename):
                return False
        
        return True
    
    def _glob_to_regex(self, pattern: str) -> str:
        """
        Convert a glob pattern to a regex pattern.
        
        Args:
            pattern: Glob pattern (e.g., "*.txt", "test*")
            
        Returns:
            Regex pattern string
        """
        # Escape special regex characters except * and ?
        pattern = re.escape(pattern)
        # Replace escaped glob wildcards with regex equivalents
        pattern = pattern.replace(r'\*', '.*')
        pattern = pattern.replace(r'\?', '.')
        # Anchor the pattern to match the entire filename
        return f'^{pattern}$'
    
    def _create_file_info(self, file_path: Path) -> FileInfo:
        """
        Create a FileInfo object from a file path.
        
        Args:
            file_path: Path to the file
            
        Returns:
            FileInfo object
        """
        return FileInfo(
            original_path=str(file_path),
            original_name=file_path.name,
            extension=file_path.suffix
        )
    
    def file_exists(self, path: str) -> bool:
        """
        Check if a file exists at the given path.
        
        Args:
            path: Path to check
            
        Returns:
            True if file exists, False otherwise
        """
        return Path(path).exists()
    
    def rename_file(self, old_path: str, new_path: str) -> Result:
        """
        Rename a single file, returning success or error.
        
        Args:
            old_path: Current path of the file
            new_path: New path for the file
            
        Returns:
            Result object indicating success or failure with error message
        """
        old_file = Path(old_path)
        new_file = Path(new_path)
        
        # Check if source file exists
        if not old_file.exists():
            return Result(
                success=False,
                error_message=f"Source file not found: {old_path}"
            )
        
        # Check if source is a file (not a directory)
        if not old_file.is_file():
            return Result(
                success=False,
                error_message=f"Source is not a file: {old_path}"
            )
        
        # Check if destination already exists
        if new_file.exists():
            return Result(
                success=False,
                error_message=f"Destination file already exists: {new_path}"
            )
        
        # Attempt to rename
        try:
            old_file.rename(new_file)
            return Result(success=True)
        except PermissionError as e:
            return Result(
                success=False,
                error_message=f"Permission denied: {str(e)}"
            )
        except OSError as e:
            return Result(
                success=False,
                error_message=f"OS error: {str(e)}"
            )
        except Exception as e:
            return Result(
                success=False,
                error_message=f"Unexpected error: {str(e)}"
            )
