# Tasks: Date-Based File Renamer

**Input**: Design documents from `/specs/001-date-file-renamer/`
**Prerequisites**: plan.md (complete), spec.md (complete), research.md (complete), data-model.md (complete), contracts/ (complete)

**Constitution Compliance**: This feature MUST adhere to all principles defined in `.specify/memory/constitution.md`:
- **Code Quality**: Type annotations, error handling, code review, max 50 lines per function
- **Testing Standards (NON-NEGOTIABLE)**: TDD mandatory - tests written first, 80% coverage minimum, Red-Green-Refactor cycle
- **UX Consistency**: Clear CLI output, actionable error messages, comprehensive help
- **Performance**: <50ms per file, 10K+ files supported, optimized date parsing

**Tests**: Tests are MANDATORY per Constitution Principle II (Testing Standards). All tasks MUST follow TDD: write tests → ensure failure → implement → verify pass.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `date_renamer/` for source, `tests/` at repository root
- **Tests mirror structure**: `tests/unit/`, `tests/integration/`, `tests/contract/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per implementation plan (pyproject.toml, date_renamer/, tests/)
- [X] T002 Initialize Python project with dependencies in pyproject.toml (python-dateutil>=2.8, pytest>=7.0, pytest-cov>=4.0, mypy>=1.0, ruff>=0.1, black>=23.0)
- [X] T003 [P] Configure linting and formatting tools (Constitution: Code Quality Standards)
  - Create pyproject.toml sections for black, ruff with max-line-length=88, max-function-lines=50
- [X] T004 [P] Configure type checking (Constitution: Code Quality Standards)
  - Create mypy.ini with strict=True, disallow_untyped_defs=True
- [X] T005 [P] Setup testing framework with coverage reporting (Constitution: Testing Standards)
  - Configure pytest.ini with testpaths=tests, coverage minimum 80%
- [X] T006 [P] Configure pre-commit hooks for quality gates (Constitution: Quality Gates)
  - Create .pre-commit-config.yaml with black, ruff, mypy hooks

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T007 [P] Create FileStatus enum in date_renamer/models.py
  - PENDING, ANALYZING, NEEDS_RENAME, SKIP_NO_DATE, SKIP_ALREADY_FORMATTED, RENAMED, ERROR
- [X] T008 [P] Create DatePattern dataclass in date_renamer/models.py
  - Attributes: pattern (str), format_name (str), priority (int), requires_validation (bool)
- [X] T009 [P] Create FileItem dataclass in date_renamer/models.py with type annotations
  - Attributes per data-model.md: path, original_name, detected_dates, selected_date, proposed_name, status, error_message
- [X] T010 [P] Create RenameOperation dataclass in date_renamer/models.py
  - Attributes: file_item, source_path, target_path, timestamp, success, error, dry_run
- [X] T011 [P] Create FolderScanResult dataclass in date_renamer/models.py
  - Attributes: folder_path, total_files, files_with_dates, files_without_dates, already_formatted, errors, scan_duration, recursive
- [X] T012 Setup logging infrastructure in date_renamer/logger.py (Constitution: Code Quality Standards)
  - Implement output formatting: [PROCESSING], [SKIP], [ERROR] prefixes
  - Color coding support (green=success, yellow=skip, red=error)
- [X] T013 [P] Create custom exception hierarchy in date_renamer/models.py
  - DateRenamerError (base), InvalidDateFormat, FileConflictError, PermissionDeniedError
- [X] T013a [P] Unit test: detect and prevent circular symbolic links in tests/unit/test_file_processor.py (Write FIRST, verify FAILS)
  - Create circular symlink test scenario, verify inode tracking prevents infinite loops
- [X] T013b [P] Implement symbolic link handling in date_renamer/file_processor.py
  - Track visited inodes in scan_folder() to detect circular links
  - Follow symlinks to files, process normally
  - Skip circular symlinks with warning

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Process Single Folder (Priority: P1) 🎯 MVP

**Goal**: Detect dates in filenames and rename files to YYYYMMDD_filename format in a single folder

**Independent Test**: Create test folder with various date formats, run application, verify correct YYYYMMDD prefix applied

### Tests for User Story 1 (MANDATORY per Constitution Principle II) ⚠️

> **CONSTITUTION REQUIREMENT**: Tests MUST be written FIRST and MUST FAIL before implementation (TDD Red-Green-Refactor cycle)

- [X] T014 [P] [US1] Unit test: detect already-formatted filenames in tests/unit/test_date_parser.py (Write FIRST, verify FAILS)
  - Test regex `^\d{8}_` matches `20241120_report.pdf`, doesn't match `report_2024-11-20.pdf`
- [X] T015 [P] [US1] Unit test: extract dates from ISO format in tests/unit/test_date_parser.py (Write FIRST, verify FAILS)
  - Test `2024-11-20` → datetime(2024, 11, 20)
- [X] T016 [P] [US1] Unit test: extract dates from US format in tests/unit/test_date_parser.py (Write FIRST, verify FAILS)
  - Test `12-31-2024` → datetime(2024, 12, 31)
- [X] T017 [P] [US1] Unit test: extract dates from month names in tests/unit/test_date_parser.py (Write FIRST, verify FAILS)
  - Test `Jan_5_2024`, `January_5_2024` → datetime(2024, 1, 5)
- [X] T018 [P] [US1] Unit test: handle multiple dates (select earliest) in tests/unit/test_date_parser.py (Write FIRST, verify FAILS)
  - Test `report_2024-01-15_edited_2024-03-20.pdf` → datetime(2024, 1, 15)
- [X] T019 [P] [US1] Unit test: ISO 8601 preference for ambiguous dates in tests/unit/test_date_parser.py (Write FIRST, verify FAILS)
  - Test `file_05-03-2024.txt` with dayfirst=False → datetime(2024, 5, 3)
- [X] T020 [P] [US1] Unit test: generate YYYYMMDD_filename format in tests/unit/test_file_processor.py (Write FIRST, verify FAILS)
  - Test `report_2024-11-20.pdf` → proposed name `20241120_report.pdf`
- [X] T021 [P] [US1] Unit test: preserve file extensions in tests/unit/test_file_processor.py (Write FIRST, verify FAILS)
  - Test various extensions: .pdf, .csv, .txt, .docx all preserved
- [X] T022 [P] [US1] Integration test: end-to-end folder processing in tests/integration/test_basic_rename.py (Write FIRST, verify FAILS)
  - Create temp folder with 5 test files, run processor, verify all renamed correctly
- [X] T023 [P] [US1] Contract test: CLI accepts folder path in tests/contract/test_cli_args.py (Write FIRST, verify FAILS)
  - Test CLI with folder argument, verify accepted and processed

### Implementation for User Story 1

> **TDD Cycle**: For each implementation task, verify tests FAIL → implement → verify tests PASS

- [X] T024 [P] [US1] Implement is_already_formatted() in date_renamer/date_parser.py (with type annotations)
  - Regex check for `^\d{8}_` pattern, return bool
- [X] T025 [P] [US1] Implement find_all_dates() in date_renamer/date_parser.py (max 50 lines per function)
  - Use dateutil.parser with fuzzy=True, dayfirst=False (ISO 8601 preference)
  - Return list[datetime] sorted chronologically
- [X] T026 [US1] Implement get_earliest_date() in date_renamer/date_parser.py
  - Call find_all_dates(), return first (earliest) date or None
- [X] T027 [P] [US1] Implement generate_proposed_name() in date_renamer/file_processor.py
  - Format: YYYYMMDD_originalfilename (remove detected date from original)
  - Validate length ≤ 255 characters
- [X] T028 [US1] Implement scan_folder() in date_renamer/file_processor.py
  - Use pathlib.Path.iterdir() for non-recursive scan
  - Create FileItem for each file, detect dates, set status
  - Return FolderScanResult
- [X] T029 [US1] Implement FileItem properties in date_renamer/models.py
  - needs_rename property, is_already_formatted property
- [X] T030 [US1] Implement rename_file() in date_renamer/file_processor.py (Constitution: all error paths)
  - Use Path.rename() with try-except for PermissionError, OSError
  - Log operation with logger, update FileItem status
- [X] T031 [US1] Create CLI entry point in date_renamer/cli.py
  - argparse setup: folder_path positional argument
  - Call scan_folder() and rename_file() for each FileItem
- [X] T032 [US1] Add __main__.py entry point in date_renamer/__main__.py
  - Enable `python -m date_renamer` execution
- [X] T033 [US1] Implement progress output in date_renamer/logger.py (Constitution: Performance Requirements)
  - Per-file output: [PROCESSING] oldname → newname
  - [SKIP] for no date or already formatted
  - [ERROR] with descriptive message
- [X] T034 [US1] Add validation and error handling (Constitution: all error paths handled)
  - Validate folder exists, readable, writable
  - Handle locked files (OSError)
  - Handle permission denied (PermissionError)
- [ ] T035 [US1] Verify test coverage meets 80% minimum (Constitution: Testing Standards)
  - Run pytest --cov=date_renamer --cov-fail-under=80
- [ ] T036 [US1] Run performance benchmarks (Constitution: <50ms per file)
  - Create test with 100 files, measure time, verify <10 seconds total

**Checkpoint**: At this point, User Story 1 should be fully functional, tested (80%+ coverage), and constitution-compliant

---

## Phase 4: User Story 2 - Preview Before Rename (Priority: P2)

**Goal**: Show proposed changes without executing renames (dry-run mode)

**Independent Test**: Run with --preview flag, verify table displayed, no files actually renamed

### Tests for User Story 2 (MANDATORY per Constitution Principle II) ⚠️

> **CONSTITUTION REQUIREMENT**: Tests MUST be written FIRST and MUST FAIL before implementation

- [ ] T037 [P] [US2] Contract test: CLI --preview flag in tests/contract/test_cli_args.py (Write FIRST, verify FAILS)
  - Test `--preview` and `-p` both accepted
- [ ] T038 [P] [US2] Contract test: preview output format in tests/contract/test_output_format.py (Write FIRST, verify FAILS)
  - Verify table structure with "Current Name" and "Proposed Name" columns
- [ ] T039 [P] [US2] Integration test: preview mode doesn't rename files in tests/integration/test_preview_mode.py (Write FIRST, verify FAILS)
  - Create temp folder with files, run with --preview, verify no files changed
- [ ] T040 [P] [US2] Integration test: preview shows accurate changes in tests/integration/test_preview_mode.py (Write FIRST, verify FAILS)
  - Verify preview output matches actual renames when executed

### Implementation for User Story 2

> **TDD Cycle**: Verify tests FAIL → implement → verify tests PASS

- [ ] T041 [P] [US2] Add --preview/-p argument to CLI in date_renamer/cli.py
  - argparse.add_argument('--preview', '-p', action='store_true')
- [ ] T042 [US2] Implement generate_preview_table() in date_renamer/file_processor.py (max 50 lines)
  - Format as table with current → proposed filename
  - Try importing rich.table.Table; if ImportError, use plain text with aligned columns
  - Plain text fallback: simple "current → proposed" line format
- [ ] T043 [US2] Update rename_file() to respect dry_run flag in date_renamer/file_processor.py
  - If dry_run=True, skip actual Path.rename(), log preview instead
- [ ] T044 [US2] Add preview output to CLI flow in date_renamer/cli.py
  - Display "Preview mode - no files will be renamed" header
  - Show preview table
  - Display "Run without --preview to execute renames" footer
- [ ] T045 [US2] Verify accessibility and UX consistency (Constitution: UX Consistency)
  - Help text explains preview mode clearly
  - Output readable without colors (screen reader compatible)
- [ ] T046 [US2] Verify test coverage meets 80% minimum
- [ ] T047 [US2] Run performance benchmarks (preview should be fast, <2s for 1000 files)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently and meet constitution standards

---

## Phase 5: User Story 3 - Recursive Folder Processing (Priority: P3)

**Goal**: Process subdirectories recursively throughout folder hierarchy

**Independent Test**: Create nested folder structure, run with --recursive, verify all levels processed

### Tests for User Story 3 (MANDATORY per Constitution Principle II) ⚠️

> **CONSTITUTION REQUIREMENT**: Tests MUST be written FIRST and MUST FAIL before implementation

- [ ] T048 [P] [US3] Contract test: CLI --recursive flag in tests/contract/test_cli_args.py (Write FIRST, verify FAILS)
  - Test `--recursive` and `-r` both accepted
- [ ] T049 [P] [US3] Integration test: recursive mode processes subfolders in tests/integration/test_recursive_mode.py (Write FIRST, verify FAILS)
  - Create 3-level folder tree with files at each level, verify all renamed
- [ ] T050 [P] [US3] Integration test: non-recursive skips subfolders in tests/integration/test_recursive_mode.py (Write FIRST, verify FAILS)
  - Without --recursive, verify only top-level files processed
- [ ] T051 [P] [US3] Unit test: recursive scan returns all files in tests/unit/test_file_processor.py (Write FIRST, verify FAILS)
  - Test pathlib.rglob() returns files at all levels

### Implementation for User Story 3

> **TDD Cycle**: Verify tests FAIL → implement → verify tests PASS

- [ ] T052 [P] [US3] Add --recursive/-r argument to CLI in date_renamer/cli.py
  - argparse.add_argument('--recursive', '-r', action='store_true')
- [ ] T053 [US3] Update scan_folder() to support recursive mode in date_renamer/file_processor.py (max 50 lines)
  - Use Path.rglob("*") for recursive, Path.iterdir() for non-recursive
  - Update FolderScanResult.recursive flag
- [ ] T054 [US3] Add progress indication for nested folders in date_renamer/logger.py
  - Show relative path for files in subfolders
  - Format: [PROCESSING] subfolder/file.txt → subfolder/20241120_file.txt
- [ ] T055 [US3] Verify performance with large folder trees (Constitution: 10K+ files)
  - Test recursive scan with 10,000 files across 100 subdirectories
- [ ] T056 [US3] Verify test coverage meets 80% minimum
- [ ] T057 [US3] Run performance benchmarks (recursive scan overhead should be minimal)

**Checkpoint**: All user stories 1, 2, and 3 should now be independently functional and constitution-compliant

---

## Phase 6: User Story 4 - Conflict Resolution (Priority: P4)

**Goal**: Handle filename conflicts by appending numeric suffixes

**Independent Test**: Create files that would conflict after rename, verify numeric suffixes applied

### Tests for User Story 4 (MANDATORY per Constitution Principle II) ⚠️

> **CONSTITUTION REQUIREMENT**: Tests MUST be written FIRST and MUST FAIL before implementation

- [X] T058 [P] [US4] Unit test: detect filename conflicts in tests/unit/test_conflict_resolver.py (Write FIRST, verify FAILS)
  - Test Path.exists() check for target filename
- [X] T059 [P] [US4] Unit test: generate incremental suffix in tests/unit/test_conflict_resolver.py (Write FIRST, verify FAILS)
  - Test `20241120_report.pdf` exists → next is `20241120_report_2.pdf`
  - Test `20241120_report_2.pdf` exists → next is `20241120_report_3.pdf`
- [X] T060 [P] [US4] Integration test: conflict resolution prevents data loss in tests/integration/test_conflict_resolution.py (Write FIRST, verify FAILS)
  - Create conflicting files, rename all, verify all exist with unique names
- [X] T061 [P] [US4] Integration test: multiple conflicts handled sequentially in tests/integration/test_conflict_resolution.py (Write FIRST, verify FAILS)
  - Create 5 files that would have same name, verify _2, _3, _4, _5 suffixes

### Implementation for User Story 4

> **TDD Cycle**: Verify tests FAIL → implement → verify tests PASS

- [X] T062 [P] [US4] Implement resolve_conflict() in date_renamer/conflict_resolver.py (max 50 lines)
  - Check if target_path.exists()
  - If exists, append _2, _3, etc. until unique name found
  - Return resolved Path
- [X] T063 [US4] Integrate conflict resolution into rename_file() in date_renamer/file_processor.py
  - Call resolve_conflict() before Path.rename()
  - Log conflict resolution: "Renamed to X_2 (conflict resolved)"
- [X] T064 [US4] Add conflict resolution to preview mode in date_renamer/file_processor.py
  - Show resolved name in preview table if conflict detected
- [ ] T065 [US4] Add error handling for unresolvable conflicts (Constitution: all error paths)
  - If 1000+ attempts fail, raise FileConflictError with actionable message
- [ ] T066 [US4] Verify test coverage meets 80% minimum
- [ ] T067 [US4] Run performance benchmarks (conflict detection should be fast O(1))

**Checkpoint**: All user stories (1-4) should now be independently functional and constitution-compliant

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final constitution compliance verification

- [ ] T068 [P] Add --verbose/-v and --quiet/-q flags to CLI in date_renamer/cli.py
  - Verbose (default): detailed per-file output
  - Quiet: only summary
- [ ] T069 [P] Implement summary statistics in date_renamer/logger.py (Constitution: UX Consistency)
  - Total files, renamed, skipped (breakdown: no date, already formatted), errors
  - Execution time
- [ ] T070 [P] Add --help documentation in date_renamer/cli.py (Constitution: accessible, comprehensive)
  - Usage examples
  - All options explained
  - Exit codes documented
- [ ] T071 [P] Add --version flag in date_renamer/cli.py
  - Display version from pyproject.toml
- [ ] T072 [P] Create README.md with installation and usage
  - pip install instructions
  - Basic usage examples
  - Link to quickstart.md
- [ ] T073 Code cleanup and refactoring (Constitution: Code Quality Standards)
  - Verify max 50 lines per function
  - Verify type annotations on all public functions
  - Add docstrings to all public functions
- [ ] T073a [P] Implement performance instrumentation (Constitution: Performance Requirements)
  - Add timing decorator for scan_folder() and rename_file()
  - Collect metrics: per-file timing, total duration, files/second rate
  - Add optional --performance flag to output detailed metrics
- [ ] T073b [P] Unit test: performance metrics collection in tests/unit/test_logger.py (Write FIRST, verify FAILS)
  - Test timing instrumentation captures operation durations
  - Verify metrics format for display
- [ ] T074 [P] Final code review pass (Constitution: peer review required)
  - Check for silent failures (should be none)
  - Verify all errors have actionable messages
  - Confirm single-purpose functions
- [ ] T075 Security hardening (Constitution: input validation, error handling)
  - Validate folder path (no traversal attacks)
  - Sanitize error messages (no sensitive path info leakage)
- [ ] T076 Final test coverage verification (Constitution: 80% minimum, 100% critical paths)
  - Run pytest --cov=date_renamer --cov-report=term-missing
  - Verify date_parser.py = 100%, file_processor.py = 100%, conflict_resolver.py = 100%
- [ ] T077 Run quickstart.md validation
  - Execute all examples from quickstart.md
  - Verify commands work as documented
  - Test on Windows, macOS, Linux if possible
- [ ] T078 Static analysis and linting pass with zero warnings (Constitution: Quality Gates)
  - Run ruff check date_renamer tests
  - Run black --check date_renamer tests
  - Run mypy date_renamer
  - Fix all warnings
- [ ] T079 Performance benchmarking final report (Constitution: Performance Requirements)
  - 100 files <10s ✓
  - 1,000 files <30s ✓
  - 10,000 files <5min ✓
  - Per-file <50ms ✓
- [ ] T080 Create distribution package
  - Test `pip install -e .` installation
  - Test `date-renamer` command works after install
  - Test `python -m date_renamer` works

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (US1 → US2 → US3 → US4)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories ✅ MVP
- **User Story 2 (P2)**: Can start after Foundational - Extends US1 but independently testable
- **User Story 3 (P3)**: Can start after Foundational - Extends US1 but independently testable
- **User Story 4 (P4)**: Can start after Foundational - Extends US1 but independently testable

### Within Each User Story

1. **Tests FIRST** (Constitution: TDD mandatory)
2. **Verify tests FAIL** (Red phase)
3. **Implement functionality** (Green phase)
4. **Verify tests PASS** (Green phase)
5. **Refactor if needed** (Refactor phase)
6. **Verify coverage ≥80%** (Constitution: Testing Standards)

### Parallel Opportunities

- **Setup Phase**: All tasks T003-T006 can run in parallel
- **Foundational Phase**: Tasks T007-T011 (models) and T012-T013 can run in parallel
- **User Story Tests**: All test tasks within a story can be written in parallel
- **User Story Implementation**: Tasks marked [P] can run in parallel
- **Different User Stories**: US2, US3, US4 can be worked on in parallel by different team members after US1 core is stable

---

## Parallel Example: User Story 1

```bash
# Launch all test writing for User Story 1 together:
Task: "Unit test: detect already-formatted filenames (T014)"
Task: "Unit test: extract dates from ISO format (T015)"
Task: "Unit test: extract dates from US format (T016)"
Task: "Unit test: extract dates from month names (T017)"

# After tests written and verified to FAIL, launch parallel implementation:
Task: "Implement is_already_formatted() (T024)"
Task: "Implement find_all_dates() (T025)"
Task: "Implement generate_proposed_name() (T027)"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (T014-T036)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Run quickstart examples, verify constitution compliance
6. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Preview) → Test independently → Deploy/Demo
4. Add User Story 3 (Recursive) → Test independently → Deploy/Demo
5. Add User Story 4 (Conflicts) → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 core + tests
   - Developer B: User Story 2 preview mode
   - Developer C: User Story 3 recursive processing
   - Developer D: User Story 4 conflict resolution
3. Stories complete and integrate independently

---

## Constitution Compliance Checklist

Before marking feature complete, verify:

- [ ] **Code Quality**: All functions ≤50 lines, type annotations on all public APIs, zero static analysis warnings
- [ ] **Testing Standards**: TDD followed (tests written first), 80%+ coverage achieved, 100% on critical paths (date_parser, file_processor, conflict_resolver)
- [ ] **UX Consistency**: CLI help comprehensive, error messages actionable, progress output clear
- [ ] **Performance**: <50ms per file, 10K+ files supported, benchmarks documented
- [ ] **Quality Gates**: Pre-commit hooks working, CI passing, code reviewed

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- **TDD is mandatory**: Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Constitution compliance checked throughout, not just at end

**Total Tasks**: 84 (6 setup + 9 foundational + 23 US1 + 11 US2 + 10 US3 + 10 US4 + 15 polish)

**Recent Changes**: Added T013a/T013b (symlink handling), T073a/T073b (performance monitoring) to address constitution requirements
