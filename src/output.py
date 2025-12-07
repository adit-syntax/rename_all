"""Output and logging functionality for the Bulk File Renamer."""

from typing import TextIO
import sys

from src.models import RenameResults


def display_results(results: RenameResults, output: TextIO = None) -> str:
    """
    Display renaming results to the user.
    
    Args:
        results: RenameResults object containing operation details
        output: Optional output stream (defaults to stdout)
        
    Returns:
        String containing the formatted output (for testing purposes)
    """
    if output is None:
        output = sys.stdout
    
    lines = []
    
    # Display file count at start
    lines.append(f"Processing {results.total_files} file(s)...")
    lines.append("")
    
    # Display each operation
    for operation in results.operations:
        if operation.success:
            lines.append(f"✓ {operation.original_name} → {operation.new_name}")
        else:
            lines.append(f"✗ {operation.original_name} → {operation.new_name}")
            if operation.error_message:
                lines.append(f"  Error: {operation.error_message}")
    
    # Display summary
    lines.append("")
    lines.append("Summary:")
    lines.append(f"  Total: {results.total_files}")
    lines.append(f"  Successful: {results.successful}")
    lines.append(f"  Failed: {results.failed}")
    lines.append(f"  Skipped: {results.skipped}")
    
    # Join all lines and write to output
    output_text = "\n".join(lines)
    output.write(output_text + "\n")
    
    return output_text


def display_file_count(count: int, output: TextIO = None) -> str:
    """
    Display the number of files to be processed at the start.
    
    Args:
        count: Number of files to process
        output: Optional output stream (defaults to stdout)
        
    Returns:
        String containing the formatted output (for testing purposes)
    """
    if output is None:
        output = sys.stdout
    
    message = f"Found {count} file(s) to process."
    output.write(message + "\n")
    
    return message
