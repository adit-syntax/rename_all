# Design Document

## Overview

The Bulk File Renamer is a command-line utility built to automate the renaming of multiple files according to user-defined patterns. The system provides a simple yet powerful interface for batch file operations, supporting prefixes, suffixes, sequential numbering, and filtering capabilities. The design emphasizes safety through dry-run mode, clear user feedback, and robust error handling.

The tool will be implemented as a standalone CLI application that can be invoked from any directory, making it easy to integrate into various workflows.

## Architecture

The system follows a layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────┐
│         CLI Interface Layer         │
│  (Argument parsing, user interaction)│
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Renaming Engine Layer          │
│  (Pattern processing, file renaming) │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│     File System Abstraction Layer   │
│  (File operations, validation)       │
└─────────────────────────────────────┘
```

**Key Design Principles:**
- **Safety First**: Dry-run mode by default to prevent accidental data loss
- **Composability**: Pattern components (prefix, suffix, numbering) can be combined flexibly
- **Robustness**: Graceful error handling with detailed feedback
- **Simplicity**: Intuitive command-line interface with sensible defaults

## Components and Interfaces

### 1. CLI Interface (`cli.py` or `cli.ts`)

**Responsibilities:**
- Parse command-line arguments
- Validate user input
- Display results and error messages
- Coordinate between user and renaming engine

**Interface:**
```python
def main(args: List[str]) -> int:
    """
    Entry point for the CLI application.
    Returns exit code (0 for success, non-zero for errors).
    """
    pass

def parse_arguments(args: List[str]) -> Config:
    """
    Parse command-line arguments into a configuration object.
    """
    pass

def display_results(results: RenameResults) -> None:
    """
    Display renaming results to the user.
    """
    pass
```

### 2. Renaming Engine (`renamer.py` or `renamer.ts`)

**Responsibilities:**
- Apply naming patterns to files
- Generate new filenames based on rules
- Coordinate file operations
- Handle collision detection and resolution

**Interface:**
```python
class FileRenamer:
    def __init__(self, config: Config):
        """Initialize renamer with configuration."""
        pass
    
    def rename_files(self, dry_run: bool = True) -> RenameResults:
        """
        Execute the renaming operation.
        Returns results including success/failure counts.
        """
        pass
    
    def generate_new_name(self, original: str, index: int) -> str:
        """
        Generate a new filename based on pattern and index.
        """
        pass
    
    def detect_collisions(self, new_names: List[str]) -> List[Collision]:
        """
        Detect if any new filenames would collide.
        """
        pass
```

### 3. File System Operations (`filesystem.py` or `filesystem.ts`)

**Responsibilities:**
- List files in directory
- Perform actual file renaming
- Validate file operations
- Handle filesystem errors

**Interface:**
```python
class FileSystem:
    def list_files(self, directory: str, filters: FileFilters) -> List[FileInfo]:
        """
        List files in directory matching filters.
        """
        pass
    
    def rename_file(self, old_path: str, new_path: str) -> Result:
        """
        Rename a single file, returning success or error.
        """
        pass
    
    def sanitize_filename(self, name: str) -> str:
        """
        Sanitize filename to be filesystem-safe.
        """
        pass
    
    def file_exists(self, path: str) -> bool:
        """
        Check if a file exists at the given path.
        """
        pass
```

### 4. Pattern Processor (`pattern.py` or `pattern.ts`)

**Responsibilities:**
- Parse and apply naming patterns
- Handle prefix, suffix, and numbering logic
- Format sequential numbers with padding

**Interface:**
```python
class PatternProcessor:
    def apply_pattern(
        self,
        original_name: str,
        prefix: Optional[str],
        suffix: Optional[str],
        number: Optional[int],
        padding: int
    ) -> str:
        """
        Apply pattern components to generate new filename.
        """
        pass
    
    def format_number(self, num: int, padding: int) -> str:
        """
        Format a number with specified padding.
        """
        pass
    
    def split_name_extension(self, filename: str) -> Tuple[str, str]:
        """
        Split filename into name and extension parts.
        """
        pass
```

## Data Models

### Config
```python
@dataclass
class Config:
    source_directory: str
    prefix: Optional[str] = None
    suffix: Optional[str] = None
    start_number: int = 1
    number_padding: int = 2
    extension_filter: Optional[str] = None
    pattern_filter: Optional[str] = None
    dry_run: bool = True
```

### FileInfo
```python
@dataclass
class FileInfo:
    original_path: str
    original_name: str
    extension: str
```

### RenameOperation
```python
@dataclass
class RenameOperation:
    original_path: str
    new_path: str
    original_name: str
    new_name: str
    success: bool
    error_message: Optional[str] = None
```

### RenameResults
```python
@dataclass
class RenameResults:
    operations: List[RenameOperation]
    total_files: int
    successful: int
    failed: int
    skipped: int
```

### FileFilters
```python
@dataclass
class FileFilters:
    extension: Optional[str] = None
    pattern: Optional[str] = None
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Pattern application universality
*For any* directory with files and any valid naming pattern, applying the pattern should result in all files being processed according to the pattern rules.
**Validates: Requirements 1.1**

### Property 2: Extension preservation
*For any* filename with an extension and any renaming pattern, the file extension should remain unchanged after the rename operation.
**Validates: Requirements 1.2**

### Property 3: Sequential numbering correctness
*For any* set of files with numbering enabled and a specified starting number N, the generated filenames should contain sequential numbers starting from N and incrementing by 1 for each file.
**Validates: Requirements 1.3, 7.1**

### Property 4: Collision-free uniqueness
*For any* set of files that would produce duplicate names, the renamer should ensure all resulting filenames are unique by appending distinguishing numbers.
**Validates: Requirements 1.4**

### Property 5: Error isolation
*For any* file that fails to rename, the renamer should continue processing all remaining files and report the error without halting execution.
**Validates: Requirements 1.5**

### Property 6: Prefix-number-name format
*For any* filename with both prefix and numbering specified, the resulting name should follow the format "prefix-number-originalname" with proper separators.
**Validates: Requirements 2.1, 2.2**

### Property 7: Filename sanitization safety
*For any* string containing filesystem-unsafe characters, the sanitization function should produce a valid filesystem-safe string that can be used as a filename.
**Validates: Requirements 2.3**

### Property 8: Complete format composition
*For any* filename with prefix, suffix, and extension specified, the resulting format should be "prefix-name-suffix.extension" with all components in correct positions.
**Validates: Requirements 3.1, 3.2, 3.4**

### Property 9: Dry-run safety
*For any* set of files processed in dry-run mode, no actual file modifications should occur on the filesystem while all proposed changes are displayed.
**Validates: Requirements 4.1, 4.3**

### Property 10: Output completeness
*For any* rename operation, the output should display both original and new filenames for each file, along with accurate counts of total, successful, and failed operations.
**Validates: Requirements 4.2, 6.1, 6.2, 6.3, 4.4**

### Property 11: Filter composition correctness
*For any* combination of extension and pattern filters, only files matching all specified filter criteria should be processed.
**Validates: Requirements 5.1, 5.2, 5.3**

### Property 12: Number padding format
*For any* number and specified padding width W, the formatted number should have at least W digits with leading zeros, and should never truncate digits when the number exceeds W digits.
**Validates: Requirements 7.2, 7.3**

### Property 13: Error message completeness
*For any* file that fails to rename, the error message should contain both the filename and a description of the failure reason.
**Validates: Requirements 6.4**

### Property 14: Exit code correctness
*For any* completed operation, the exit code should be 0 if all files were processed successfully, and non-zero if any errors occurred.
**Validates: Requirements 6.5**

## Error Handling

The system implements comprehensive error handling at multiple levels:

### File System Errors
- **Permission Denied**: Log error with filename and continue processing other files
- **File Not Found**: Skip file and log warning (may have been moved/deleted during operation)
- **Disk Full**: Halt operation and report error with clear message
- **Invalid Path**: Validate paths before processing and reject with clear error message

### Input Validation Errors
- **Invalid Directory**: Check directory exists and is accessible before processing
- **Invalid Pattern**: Validate pattern syntax and reject malformed patterns early
- **Invalid Filters**: Validate filter syntax (regex patterns, extension format)
- **Conflicting Options**: Detect and report conflicting configuration options

### Collision Handling
- **Name Collisions**: Automatically append numbers to ensure uniqueness
- **Existing File Conflicts**: Detect if new name would overwrite existing file and handle appropriately
- **Case-Insensitive Filesystems**: Handle collisions on case-insensitive systems (Windows, macOS)

### Error Recovery
- **Partial Failures**: Continue processing remaining files after individual failures
- **Transaction Safety**: Consider implementing rollback capability for batch operations
- **Error Logging**: Maintain detailed error log for debugging and user review

## Testing Strategy

The testing strategy employs both unit testing and property-based testing to ensure comprehensive coverage and correctness.

### Unit Testing Approach

Unit tests will focus on:
- **Specific examples**: Test common renaming scenarios (e.g., "a.cpp" → "assignment-01.cpp")
- **Edge cases**: Empty directories, files without extensions, single file operations
- **Error conditions**: Permission errors, invalid paths, disk full scenarios
- **Component integration**: Verify components work together correctly
- **CLI parsing**: Test argument parsing with various input combinations

Example unit tests:
- Test renaming a single file with prefix
- Test handling of files without extensions
- Test error when directory doesn't exist
- Test dry-run mode produces no changes

### Property-Based Testing Approach

Property-based testing will verify universal properties using **Hypothesis** (for Python) or **fast-check** (for TypeScript/JavaScript). Each property test should run a minimum of 100 iterations with randomly generated inputs.

**Test Data Generators:**
- Random filenames with various extensions
- Random prefixes and suffixes with special characters
- Random directory structures with varying file counts
- Random filter patterns and extension lists
- Random numbering configurations (start number, padding)

**Property Test Requirements:**
- Each property-based test MUST run at least 100 iterations
- Each test MUST be tagged with a comment referencing the design document property
- Tag format: `# Feature: bulk-file-renamer, Property N: [property description]`
- Tests should use smart generators that constrain inputs to valid ranges

**Key Properties to Test:**
1. Extension preservation across all rename operations
2. Sequential numbering correctness for any file set
3. Uniqueness guarantee for collision scenarios
4. Dry-run safety (no filesystem modifications)
5. Format composition correctness (prefix-name-suffix.ext)
6. Filter correctness (only matching files processed)
7. Number padding format correctness
8. Error isolation (failures don't stop processing)

### Integration Testing

- **End-to-end scenarios**: Test complete workflows from CLI input to file renaming
- **Filesystem integration**: Test actual file operations on real filesystem
- **Cross-platform testing**: Verify behavior on Windows, macOS, and Linux
- **Large-scale testing**: Test with directories containing hundreds of files

### Test Organization

```
tests/
├── unit/
│   ├── test_cli.py
│   ├── test_renamer.py
│   ├── test_pattern.py
│   └── test_filesystem.py
├── property/
│   ├── test_properties_core.py
│   ├── test_properties_format.py
│   └── test_properties_filters.py
└── integration/
    └── test_end_to_end.py
```

## Implementation Notes

### Technology Choices

**Language**: Python 3.8+ (recommended for cross-platform CLI tools)
- Excellent standard library for file operations
- Rich ecosystem for CLI tools (argparse, click)
- Hypothesis library for property-based testing

**Alternative**: TypeScript/Node.js
- Good for developers familiar with JavaScript ecosystem
- fast-check library for property-based testing
- Cross-platform with Node.js

### CLI Framework

Use **argparse** (Python) or **commander** (Node.js) for argument parsing:
- Automatic help generation
- Type validation
- Subcommand support for future extensions

### File Operations

- Use `pathlib` (Python) or `path` module (Node.js) for cross-platform path handling
- Implement atomic rename operations where possible
- Handle symbolic links appropriately (follow or skip)

### Performance Considerations

- Process files in batches for large directories
- Consider parallel processing for very large file sets (with caution for filesystem limits)
- Lazy evaluation for file listing to handle large directories efficiently

### Security Considerations

- Validate all user inputs to prevent path traversal attacks
- Sanitize filenames to prevent command injection
- Respect filesystem permissions and fail gracefully
- Never follow symbolic links outside the target directory

### Future Extensions

Potential features for future versions:
- Undo capability (store rename history)
- Regular expression support in patterns
- Date/time placeholders in patterns
- Recursive directory processing
- Configuration file support
- Interactive mode for reviewing each rename
