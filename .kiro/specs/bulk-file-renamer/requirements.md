# Requirements Document

## Introduction

The Bulk File Renamer is a command-line utility that enables users to rename multiple files in a directory according to customizable patterns. The system addresses the tedious task of manually renaming large numbers of files (such as assignment files, contest solutions, or photos) by providing automated pattern-based renaming with support for prefixes, suffixes, and sequential numbering.

## Glossary

- **Renamer**: The system that performs bulk file renaming operations
- **Source Directory**: The folder containing files to be renamed
- **Pattern**: A template string that defines how files should be renamed
- **Prefix**: Text added to the beginning of a filename
- **Suffix**: Text added to the end of a filename (before the extension)
- **Sequential Number**: An incrementing number added to filenames to maintain uniqueness
- **File Extension**: The portion of a filename after the final dot (e.g., .jpg, .cpp, .py)
- **Dry Run**: A simulation mode that shows what changes would be made without actually renaming files

## Requirements

### Requirement 1

**User Story:** As a student, I want to rename multiple assignment files with a descriptive pattern, so that I can organize my coursework files meaningfully.

#### Acceptance Criteria

1. WHEN a user specifies a source directory and a naming pattern, THE Renamer SHALL apply the pattern to all files in that directory
2. WHEN applying a pattern, THE Renamer SHALL preserve the original file extensions
3. WHEN the pattern includes a numbering placeholder, THE Renamer SHALL replace it with sequential numbers starting from 1
4. WHEN multiple files would result in the same name, THE Renamer SHALL ensure uniqueness by appending sequential numbers
5. WHEN a file cannot be renamed, THE Renamer SHALL log the error and continue processing remaining files

### Requirement 2

**User Story:** As a photographer, I want to add meaningful prefixes to my photo filenames, so that I can identify photo collections by their names.

#### Acceptance Criteria

1. WHEN a user specifies a prefix, THE Renamer SHALL prepend the prefix to each filename
2. WHEN both prefix and numbering are specified, THE Renamer SHALL format the output as prefix-number-originalname
3. WHEN a prefix contains special characters, THE Renamer SHALL sanitize them to filesystem-safe characters
4. WHEN no prefix is specified, THE Renamer SHALL use the original filename as the base

### Requirement 3

**User Story:** As a developer, I want to add suffixes to filenames before the extension, so that I can add metadata or version information to files.

#### Acceptance Criteria

1. WHEN a user specifies a suffix, THE Renamer SHALL insert the suffix before the file extension
2. WHEN both suffix and extension exist, THE Renamer SHALL maintain the format filename-suffix.extension
3. WHEN a file has no extension, THE Renamer SHALL append the suffix to the end of the filename
4. WHEN both prefix and suffix are specified, THE Renamer SHALL apply both in the correct positions

### Requirement 4

**User Story:** As a user, I want to preview renaming changes before they are applied, so that I can verify the results without risking data loss.

#### Acceptance Criteria

1. WHEN a user enables dry run mode, THE Renamer SHALL display all proposed changes without modifying any files
2. WHEN displaying dry run results, THE Renamer SHALL show both the original and new filename for each file
3. WHEN dry run mode is disabled, THE Renamer SHALL perform actual file renaming operations
4. WHEN dry run completes, THE Renamer SHALL display a summary count of files that would be affected

### Requirement 5

**User Story:** As a user, I want to filter which files get renamed by extension or pattern, so that I can selectively rename only relevant files.

#### Acceptance Criteria

1. WHEN a user specifies a file extension filter, THE Renamer SHALL process only files matching that extension
2. WHEN a user specifies a filename pattern filter, THE Renamer SHALL process only files matching that pattern
3. WHEN multiple filters are specified, THE Renamer SHALL process files matching all filter criteria
4. WHEN no filters are specified, THE Renamer SHALL process all files in the directory
5. WHEN a filter matches no files, THE Renamer SHALL report that no files were found to rename

### Requirement 6

**User Story:** As a user, I want clear feedback about the renaming process, so that I understand what changes were made and if any errors occurred.

#### Acceptance Criteria

1. WHEN the renaming process starts, THE Renamer SHALL display the number of files to be processed
2. WHEN each file is renamed successfully, THE Renamer SHALL log the old and new filenames
3. WHEN the renaming process completes, THE Renamer SHALL display a summary with success and failure counts
4. WHEN an error occurs during renaming, THE Renamer SHALL display a clear error message with the filename and reason
5. WHEN all operations complete, THE Renamer SHALL exit with an appropriate status code

### Requirement 7

**User Story:** As a user, I want to specify custom numbering formats, so that I can control the padding and starting number of sequential numbering.

#### Acceptance Criteria

1. WHEN a user specifies a starting number, THE Renamer SHALL begin sequential numbering from that value
2. WHEN a user specifies number padding, THE Renamer SHALL format numbers with leading zeros to the specified width
3. WHEN numbering exceeds the padding width, THE Renamer SHALL expand the number without truncation
4. WHEN no padding is specified, THE Renamer SHALL use minimal digits without leading zeros
