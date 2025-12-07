# Bulk File Renamer

A powerful command-line utility for batch file renaming with support for prefixes, suffixes, sequential numbering, and flexible filtering. Perfect for organizing photos, assignment files, or any collection of files that need systematic renaming.

## Features

- 🔢 Sequential numbering with customizable padding
- 📝 Add prefixes and suffixes to filenames
- 🔍 Filter files by extension or glob pattern
- 🛡️ Safe dry-run mode (preview changes before applying)
- ⚡ Automatic collision detection and resolution
- 🎯 Preserves file extensions
- 🔄 Continues processing even if individual files fail
- 📊 Detailed operation summary and error reporting

## Installation

### Requirements

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```bash
python bulk-rename.py <directory> [options]
```

### Your First Rename (Safe Preview)

```bash
# Preview what would happen (no files are modified)
python bulk-rename.py . --prefix photo

# Output shows:
# DRY RUN MODE - No files will be modified
# ✓ IMG_001.jpg → photo-01-IMG_001.jpg
# ✓ IMG_002.jpg → photo-02-IMG_002.jpg
```

### Actually Rename Files

```bash
# Add --no-dry-run to perform actual renaming
python bulk-rename.py . --prefix photo --no-dry-run
```

## Usage Examples

### For Photographers

```bash
# Rename vacation photos with sequential numbering
python bulk-rename.py ~/Pictures/Vacation2024 --prefix vacation --padding 3 --no-dry-run

# Before: DSC_1234.jpg, DSC_1235.jpg
# After:  vacation-001-DSC_1234.jpg, vacation-002-DSC_1235.jpg
```

### For Students

```bash
# Organize assignment files
python bulk-rename.py ./submissions --prefix assignment --suffix final --extension-filter .cpp --no-dry-run

# Before: solution.cpp, code.cpp
# After:  assignment-01-solution-final.cpp, assignment-02-code-final.cpp
```

### For Developers

```bash
# Rename test files with specific pattern
python bulk-rename.py ./tests --prefix test --pattern-filter "*.py" --start-number 10 --no-dry-run

# Before: helper.py, utils.py
# After:  test-10-helper.py, test-11-utils.py
```

### Backup Files

```bash
# Add backup suffix to all text files
python bulk-rename.py . --suffix backup --extension-filter .txt --no-dry-run

# Before: notes.txt, todo.txt
# After:  notes-backup.txt, todo-backup.txt
```

## Command-Line Options

### Required Arguments

- `directory` - Path to the folder containing files to rename

### Optional Arguments

#### Pattern Options
- `--prefix TEXT` - Add text to the beginning of filenames
- `--suffix TEXT` - Add text before the file extension
- `--start-number N` - Start sequential numbering from N (default: 1)
- `--padding N` - Number of digits with leading zeros (default: 2)

#### Filter Options
- `--extension-filter EXT` - Only process files with this extension (e.g., `.txt` or `txt`)
- `--pattern-filter PATTERN` - Only process files matching glob pattern (e.g., `test_*`)

#### Execution Mode
- `--dry-run` - Preview changes without modifying files (default, safe mode)
- `--no-dry-run` - Actually perform the file renaming

### Getting Help

```bash
python bulk-rename.py --help
```

## Advanced Usage

### Combining Multiple Options

```bash
# Complex rename: filter, prefix, suffix, custom numbering
python bulk-rename.py ./files \
  --prefix project \
  --suffix v2 \
  --start-number 100 \
  --padding 4 \
  --extension-filter .py \
  --no-dry-run

# Before: main.py, utils.py
# After:  project-0100-main-v2.py, project-0101-utils-v2.py
```

### Using Both Filters

```bash
# Only rename Python test files
python bulk-rename.py . \
  --extension-filter .py \
  --pattern-filter "test_*" \
  --prefix unittest \
  --no-dry-run
```

### Making the Script Executable (Unix/Linux/macOS)

```bash
chmod +x bulk-rename.py
./bulk-rename.py <directory> [options]
```

## Safety Features

1. **Dry-run by default** - Always previews changes unless you explicitly use `--no-dry-run`
2. **Collision detection** - Automatically handles duplicate names by appending numbers
3. **Extension preservation** - Never loses or corrupts file extensions
4. **Error isolation** - Continues processing other files if one fails
5. **Detailed reporting** - Shows exactly what succeeded, failed, or was skipped

## Output Format

```
DRY RUN MODE - No files will be modified

Processing 3 file(s)...

✓ file1.txt → assignment-01-file1.txt
✓ file2.txt → assignment-02-file2.txt
✗ file3.txt → Error: Permission denied

Summary:
  Total: 3
  Successful: 2
  Failed: 1
  Skipped: 0
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run specific test suite
pytest tests/unit/
pytest tests/property/
pytest tests/integration/

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=src --cov-report=html
```

### Test Coverage

The project includes comprehensive testing:
- **Unit tests** - Test individual components
- **Property-based tests** - Test universal properties with random inputs (using Hypothesis)
- **Integration tests** - Test complete workflows

### Project Structure

```
bulk-file-renamer/
├── bulk-rename.py         # Main executable script
├── src/
│   ├── __init__.py
│   ├── cli.py            # Command-line interface
│   ├── models.py         # Data models (Config, FileInfo, etc.)
│   ├── pattern.py        # Pattern processing and formatting
│   ├── filesystem.py     # File system operations
│   ├── renamer.py        # Core renaming engine
│   └── output.py         # Output formatting and display
├── tests/
│   ├── unit/             # Unit tests for each module
│   ├── property/         # Property-based tests
│   └── integration/      # End-to-end integration tests
├── requirements.txt      # Python dependencies
├── pytest.ini           # Pytest configuration
└── README.md            # This file
```

## Troubleshooting

### Permission Errors

If you get permission errors:
- Check that you have write permissions in the target directory
- On Unix systems, you may need to use `sudo` (not recommended) or change directory permissions

### Files Not Being Renamed

- Make sure you're using `--no-dry-run` to actually perform renaming
- Check that your filters match the files you want to rename
- Verify the directory path is correct

### Unexpected Results

- Always test with dry-run first (it's the default)
- Check the preview output carefully before using `--no-dry-run`
- Use `--help` to verify your command syntax

## Contributing

Contributions are welcome! Please ensure:
- All tests pass (`pytest`)
- New features include tests
- Code follows existing style conventions

## License

This project is provided as-is for educational and practical use.

## Support

For issues or questions:
1. Check the examples in this README
2. Run with `--help` for command syntax
3. Test with dry-run mode first to understand behavior
