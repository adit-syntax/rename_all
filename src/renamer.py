"""Core renaming engine for the Bulk File Renamer."""

from pathlib import Path
from typing import List, Dict, Set
from collections import Counter

from src.models import Config, FileInfo, RenameOperation, RenameResults
from src.pattern import PatternProcessor
from src.filesystem import FileSystem


class FileRenamer:
    """Handles the core file renaming logic."""
    
    def __init__(self, config: Config):
        """
        Initialize renamer with configuration.
        
        Args:
            config: Configuration object with renaming parameters
        """
        self.config = config
        self.pattern_processor = PatternProcessor()
        self.filesystem = FileSystem()
    
    def generate_new_name(self, original: str, index: int) -> str:
        """
        Generate a new filename based on pattern and index.
        
        Args:
            original: Original filename
            index: Sequential index for numbering (0-based, will be adjusted by start_number)
            
        Returns:
            New filename with pattern applied
        """
        # Calculate the actual number to use (index + start_number)
        number = index + self.config.start_number if self.config.start_number else None
        
        # Apply the pattern
        new_name = self.pattern_processor.apply_pattern(
            original_name=original,
            prefix=self.config.prefix,
            suffix=self.config.suffix,
            number=number,
            padding=self.config.number_padding
        )
        
        return new_name
    
    def detect_collisions(self, new_names: List[str]) -> Dict[str, int]:
        """
        Detect if any new filenames would collide.
        
        Args:
            new_names: List of proposed new filenames
            
        Returns:
            Dictionary mapping filenames to their collision count (>1 means collision)
        """
        return dict(Counter(new_names))
    
    def resolve_collisions(self, new_names: List[str]) -> List[str]:
        """
        Resolve collisions by appending numbers to duplicate names.
        
        Args:
            new_names: List of proposed new filenames (may contain duplicates)
            
        Returns:
            List of unique filenames with collisions resolved
        """
        # Track how many times we've seen each name
        name_counts: Dict[str, int] = {}
        resolved_names: List[str] = []
        
        for name in new_names:
            if name not in name_counts:
                # First occurrence - use as is
                name_counts[name] = 1
                resolved_names.append(name)
            else:
                # Collision detected - append a number
                name_counts[name] += 1
                count = name_counts[name]
                
                # Split name and extension
                name_part, ext = self.pattern_processor.split_name_extension(name)
                
                # Append the collision number
                unique_name = f"{name_part}_{count}{ext}"
                resolved_names.append(unique_name)
        
        return resolved_names
    
    def rename_files(self, dry_run: bool = True) -> RenameResults:
        """
        Execute the renaming operation.
        
        Args:
            dry_run: If True, simulate changes without modifying files
            
        Returns:
            RenameResults with details of all operations
        """
        from src.models import FileFilters
        
        # Create filters from config
        filters = FileFilters(
            extension=self.config.extension_filter,
            pattern=self.config.pattern_filter
        )
        
        # Get list of files to process
        try:
            files = self.filesystem.list_files(self.config.source_directory, filters)
        except (FileNotFoundError, PermissionError, NotADirectoryError) as e:
            # Return empty results with error
            return RenameResults(
                operations=[],
                total_files=0,
                successful=0,
                failed=0,
                skipped=0
            )
        
        # Generate new names for all files
        new_names = []
        for i, file_info in enumerate(files):
            new_name = self.generate_new_name(file_info.original_name, i)
            new_names.append(new_name)
        
        # Resolve any collisions
        resolved_names = self.resolve_collisions(new_names)
        
        # Create operations
        operations: List[RenameOperation] = []
        source_dir = Path(self.config.source_directory)
        
        for file_info, new_name in zip(files, resolved_names):
            old_path = file_info.original_path
            new_path = str(source_dir / new_name)
            
            if dry_run:
                # Dry run - just record what would happen
                operation = RenameOperation(
                    original_path=old_path,
                    new_path=new_path,
                    original_name=file_info.original_name,
                    new_name=new_name,
                    success=True,
                    error_message=None
                )
            else:
                # Actually perform the rename
                result = self.filesystem.rename_file(old_path, new_path)
                operation = RenameOperation(
                    original_path=old_path,
                    new_path=new_path,
                    original_name=file_info.original_name,
                    new_name=new_name,
                    success=result.success,
                    error_message=result.error_message
                )
            
            operations.append(operation)
        
        # Calculate statistics
        total_files = len(operations)
        successful = sum(1 for op in operations if op.success)
        failed = sum(1 for op in operations if not op.success)
        skipped = 0  # No files skipped in this implementation
        
        return RenameResults(
            operations=operations,
            total_files=total_files,
            successful=successful,
            failed=failed,
            skipped=skipped
        )
