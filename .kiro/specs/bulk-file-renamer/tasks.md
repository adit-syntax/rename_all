# Implementation Plan

- [x] 1. Set up project structure and core data models





  - Create directory structure for the project (src/, tests/)
  - Define data models: Config, FileInfo, RenameOperation, RenameResults, FileFilters
  - Set up testing framework (pytest for Python or jest for TypeScript)
  - Configure property-based testing library (Hypothesis or fast-check)
  - _Requirements: All requirements (foundation)_


- [x] 2. Implement pattern processing and filename formatting



  - Create PatternProcessor class with methods for splitting name/extension
  - Implement format_number method with padding support
  - Implement apply_pattern method that combines prefix, suffix, and numbering
  - _Requirements: 2.1, 2.2, 3.1, 3.2, 7.2_

- [x] 2.1 Write property test for extension preservation







  - **Property 2: Extension preservation**
  - **Validates: Requirements 1.2**

- [x] 2.2 Write property test for complete format composition







  - **Property 8: Complete format composition**
  - **Validates: Requirements 3.1, 3.2, 3.4**

- [x] 2.3 Write property test for number padding format







  - **Property 12: Number padding format**
  - **Validates: Requirements 7.2, 7.3**

- [x] 2.4 Write property test for prefix-number-name format







  - **Property 6: Prefix-number-name format**
  - **Validates: Requirements 2.1, 2.2**
- [x] 3. Implement filename sanitization




- [ ] 3. Implement filename sanitization

  - Create sanitize_filename function to handle special characters
  - Map unsafe characters to safe alternatives (e.g., "/" → "-", ":" → "-")
  - Handle edge cases (empty strings, all-special-char strings)
  - _Requirements: 2.3_

- [x] 3.1 Write property test for filename sanitization safety







  - **Property 7: Filename sanitization safety**
  - **Validates: Requirements 2.3**


- [x] 4. Implement file system operations layer




  - Create FileSystem class with list_files method
  - Implement file_exists and rename_file methods with error handling
  - Add support for filtering by extension and pattern
  - Handle filesystem errors gracefully (permissions, not found, etc.)
  - _Requirements: 5.1, 5.2, 5.3, 1.5_

- [x] 4.1 Write property test for filter composition correctness







  - **Property 11: Filter composition correctness**
  - **Validates: Requirements 5.1, 5.2, 5.3**


- [x] 4.2 Write unit tests for filesystem operations






  - Test file listing with various filters
  - Test error handling for permission denied, file not found
  - Test file_exists and rename_file methods


- [x] 5. Implement core renaming engine




  - Create FileRenamer class with initialization from Config
  - Implement generate_new_name method using PatternProcessor
  - Implement sequential numbering logic starting from configured start number
  - Add collision detection and resolution (append numbers for uniqueness)
  - _Requirements: 1.1, 1.3, 1.4, 7.1_

- [x] 5.1 Write property test for sequential numbering correctness







  - **Property 3: Sequential numbering correctness**
  - **Validates: Requirements 1.3, 7.1**

- [x] 5.2 Write property test for collision-free uniqueness







  - **Property 4: Collision-free uniqueness**
  - **Validates: Requirements 1.4**

- [x] 5.3 Write property test for pattern application universality







  - **Property 1: Pattern application universality**
  - **Validates: Requirements 1.1**

- [x] 6. Implement dry-run and actual rename execution



  - Add rename_files method with dry_run parameter
  - Implement dry-run mode that simulates changes without modifying files
  - Implement actual rename mode that performs file operations
  - Track operations in RenameOperation objects
  - _Requirements: 4.1, 4.3_

- [x] 6.1 Write property test for dry-run safety







  - **Property 9: Dry-run safety**
  - **Validates: Requirements 4.1, 4.3**

- [x] 7. Implement error handling and resilience




  - Add try-catch blocks around file operations
  - Implement error logging for failed operations
  - Ensure processing continues after individual file failures
  - Collect all errors in RenameResults
  - _Requirements: 1.5, 6.4_

- [x] 7.1 Write property test for error isolation





  - **Property 5: Error isolation**
  - **Validates: Requirements 1.5**

- [x] 7.2 Write property test for error message completeness







  - **Property 13: Error message completeness**
  - **Validates: Requirements 6.4**
- [x] 7.3 Write unit tests for error scenarios




- [x] 7.3 Write unit tests for error scenarios



  - Test handling of permission errors
  - Test handling of non-existent files
  - Test handling of invalid paths


- [x] 8. Implement output and logging



  - Create display_results function to show rename operations
  - Display original and new filenames for each operation
  - Show summary with counts (total, successful, failed, skipped)
  - Display file count at start of processing
  - _Requirements: 4.2, 6.1, 6.2, 6.3, 4.4_

- [x] 8.1 Write property test for output completeness







  - **Property 10: Output completeness**
  - **Validates: Requirements 4.2, 6.1, 6.2, 6.3, 4.4**
- [x] 9. Implement CLI interface and argument parsing













- [ ] 9. Implement CLI interface and argument parsing

  - Create main entry point function
  - Implement parse_arguments using argparse or commander
  - Add arguments: directory, prefix, suffix, start-number, padding, extension-filter, pattern-filter, dry-run
  - Add help text and usage examples
  - Validate required arguments and provide clear error messages


  - _Requirements: All requirements (interface)_



- [x] 9.1 Write unit tests for CLI argument parsing





  - Test parsing of all argument combinations
  - Test validation of required arguments



  - Test default values





  - Test error messages for invalid inputs






- [x] 10. Implement exit code handling












  - Return 0 exit code when all operations succeed
  - Return non-zero exit code when any errors occur
  - Integrate exit code logic into main function
  - _Requirements: 6.5_
- [x] 10.1 Write property test for exit code correctness




- [x] 10.1 Write property test for exit code correctness




  - **Property 14: Exit code correctness**
  - **Validates: Requirements 6.5**

- [x] 11. Wire everything together and create executable





  - Connect CLI to FileRenamer to FileSystem
  - Create executable script or entry point
  - Add shebang for Unix systems (if Python)
  - Test end-to-end flow with real files
  - _Requirements: All requirements_
-

- [x] 11.1 Write integration tests for end-to-end scenarios





  - Test complete workflow from CLI to file renaming
  - Test with various file sets and configurations
  - Test cross-platform compatibility


- [x] 12. Final checkpoint - Ensure all tests pass





  - Ensure all tests pass, ask the user if questions arise.
