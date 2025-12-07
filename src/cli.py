"""Command-line interface for the Bulk File Renamer."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from src.models import Config
from src.renamer import FileRenamer
from src.output import display_results


def parse_arguments(args: Optional[List[str]] = None) -> Config:
    """
    Parse command-line arguments into a configuration object.
    
    Args:
        args: List of command-line arguments (defaults to sys.argv[1:])
        
    Returns:
        Config object with parsed arguments
        
    Raises:
        SystemExit: If arguments are invalid or help is requested
    """
    parser = argparse.ArgumentParser(
        prog='bulk-file-renamer',
        description='Rename multiple files in a directory according to customizable patterns.',
        epilog='''
Examples:
  # Add prefix to all files in current directory (dry-run)
  %(prog)s . --prefix assignment
  
  # Add prefix and sequential numbering with padding
  %(prog)s /path/to/files --prefix photo --start-number 1 --padding 3
  
  # Add suffix before extension
  %(prog)s . --suffix backup
  
  # Filter by extension and add prefix
  %(prog)s . --prefix solution --extension-filter .cpp
  
  # Filter by pattern and rename
  %(prog)s . --prefix test --pattern-filter "test_*"
  
  # Actually perform the rename (not dry-run)
  %(prog)s . --prefix assignment --no-dry-run
        ''',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Required arguments
    parser.add_argument(
        'directory',
        type=str,
        help='Source directory containing files to rename'
    )
    
    # Optional pattern arguments
    parser.add_argument(
        '--prefix',
        type=str,
        default=None,
        help='Prefix to add to filenames'
    )
    
    parser.add_argument(
        '--suffix',
        type=str,
        default=None,
        help='Suffix to add before file extension'
    )
    
    # Numbering arguments
    parser.add_argument(
        '--start-number',
        type=int,
        default=1,
        help='Starting number for sequential numbering (default: 1)'
    )
    
    parser.add_argument(
        '--padding',
        type=int,
        default=2,
        help='Number of digits for padding with leading zeros (default: 2)'
    )
    
    # Filter arguments
    parser.add_argument(
        '--extension-filter',
        type=str,
        default=None,
        help='Filter files by extension (e.g., .txt or txt)'
    )
    
    parser.add_argument(
        '--pattern-filter',
        type=str,
        default=None,
        help='Filter files by glob pattern (e.g., "test_*")'
    )
    
    # Execution mode
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=True,
        dest='dry_run',
        help='Preview changes without modifying files (default)'
    )
    
    parser.add_argument(
        '--no-dry-run',
        action='store_false',
        dest='dry_run',
        help='Actually perform the file renaming'
    )
    
    # Parse arguments
    parsed = parser.parse_args(args)
    
    # Validate directory exists
    dir_path = Path(parsed.directory)
    if not dir_path.exists():
        parser.error(f"Directory does not exist: {parsed.directory}")
    
    if not dir_path.is_dir():
        parser.error(f"Path is not a directory: {parsed.directory}")
    
    # Validate padding is positive
    if parsed.padding < 0:
        parser.error("Padding must be a non-negative integer")
    
    # Create and return Config object
    return Config(
        source_directory=parsed.directory,
        prefix=parsed.prefix,
        suffix=parsed.suffix,
        start_number=parsed.start_number,
        number_padding=parsed.padding,
        extension_filter=parsed.extension_filter,
        pattern_filter=parsed.pattern_filter,
        dry_run=parsed.dry_run
    )


def main(args: Optional[List[str]] = None) -> int:
    """
    Entry point for the CLI application.
    
    Args:
        args: List of command-line arguments (defaults to sys.argv[1:])
        
    Returns:
        Exit code (0 for success, non-zero for errors)
    """
    try:
        # Parse arguments
        config = parse_arguments(args)
        
        # Create renamer
        renamer = FileRenamer(config)
        
        # Display mode
        if config.dry_run:
            print("DRY RUN MODE - No files will be modified")
            print()
        
        # Execute renaming
        results = renamer.rename_files(dry_run=config.dry_run)
        
        # Display results
        display_results(results)
        
        # Determine exit code
        if results.failed > 0:
            return 1
        else:
            return 0
            
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
