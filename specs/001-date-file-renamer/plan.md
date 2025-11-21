# Implementation Plan: Date-Based File Renamer

**Branch**: `001-date-file-renamer` | **Date**: 2025-11-20 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-date-file-renamer/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a Python command-line application that standardizes date formats in filenames by detecting dates in various formats and renaming files to `YYYYMMDD_originalfilename` format. The application will use the dateutil library for robust date parsing with ISO 8601 preference for ambiguous cases, handle multiple dates by using the earliest chronological date, provide preview mode before renaming, and support recursive folder processing with detailed per-file progress output.

## Technical Context

**Language/Version**: Python 3.11+ (requires modern type hints and pathlib support)  
**Primary Dependencies**: 
- python-dateutil>=2.8 (date parsing with fuzzy matching and format detection)
- argparse (CLI argument handling, built-in)
- pathlib (cross-platform file operations, built-in)
- typing (type annotations, built-in)

**Optional Dependencies**:
- rich>=13.0 (enhanced CLI output with tables and colors; fallback to plain text if unavailable)

**Storage**: Local filesystem only (no database, operates directly on files)  
**Testing**: pytest with pytest-cov for coverage reporting  
**Target Platform**: Cross-platform CLI (Windows, macOS, Linux) with Python 3.11+
**Project Type**: Single Python project (command-line utility)  
**Performance Goals**: 
- Process 100 files in <10 seconds
- Individual file rename <50ms
- Support folders with 10,000+ files without degradation

**Constraints**: 
- Must handle OS filename limits (255 chars on most systems)
- Must respect file system permissions
- Must handle locked/open files gracefully
- No silent failures - all errors must be reported
- CLI must be responsive (no blocking operations)

**Scale/Scope**: 
- Single-user local file operations
- No network/cloud dependencies
- ~1000 LOC for MVP (excluding tests)
- 4 prioritized user stories (P1-P4)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Code Quality Standards**

- [x] Static analysis tools configured (linter, formatter, type checker)
  - black (formatter), ruff (linter), mypy (type checker)
- [x] Code review process defined with designated reviewers
  - All PRs require approval before merge
- [x] Maximum function length limits documented (50 lines guideline)
  - Enforced via ruff configuration
- [x] Error handling strategy defined for all error paths
  - Try-except blocks for file operations, permissions, locked files
  - Custom exceptions for domain errors (InvalidDateFormat, FileConflict)
  - All errors logged and reported to user with actionable messages

**II. Testing Standards (NON-NEGOTIABLE)**

- [x] TDD workflow confirmed: Tests will be written BEFORE implementation
  - Red-Green-Refactor cycle enforced for all features
- [x] Test coverage targets set (minimum 80%, critical paths 100%)
  - pytest-cov configured with --cov-fail-under=80
  - Date parsing, file renaming, conflict resolution = 100% coverage
- [x] Test types identified: unit, integration, contract tests
  - Unit: date parsing, filename manipulation, validation logic
  - Integration: end-to-end folder processing with real files
  - Contract: CLI interface, output format, error messages
- [x] Unit test performance target met (<10 seconds for full suite)
  - Tests use temporary directories and small file sets
  - Mocking for slow I/O operations where appropriate

**III. User Experience Consistency**

- [x] Design system/tokens identified or created
  - CLI output format: consistent message structure
  - Color coding (if terminal supports): green=success, yellow=skip, red=error
  - Progress format: "[PROCESSING] filename.ext" for each file
- [x] Accessibility requirements defined (WCAG 2.1 Level AA)
  - CLI accessible to screen readers (plain text output)
  - --help documentation comprehensive and clearly structured
  - Error messages describe issue and suggest remedy
- [N/A] Responsive design breakpoints specified (CLI application)
- [x] Error message patterns and loading state designs documented
  - Error format: "ERROR: [description] - [suggested action]"
  - Progress per file: detailed output showing each file processed
  - Summary at end: total processed, renamed, skipped, errors

**IV. Performance Requirements**

- [x] Response time targets specified (API: 500ms p95, critical: 200ms p95)
  - File rename operations: <50ms per file
  - Folder scanning: immediate start, streaming results
- [N/A] Page load budget confirmed (2s on 3G) (CLI application)
- [N/A] Database query optimization strategy defined (no database)
- [N/A] Asset optimization approach specified (bundle size: 250KB gzipped) (CLI tool)
- [x] Performance monitoring/instrumentation planned
  - Timing instrumentation for scan_folder() and rename_file() operations
  - Performance metrics collection: per-file timing, total duration, memory usage
  - Benchmark tests for 100, 1000, 10000 file scenarios
  - Performance report generation in verbose mode

**Quality Gates Confirmed**

- [x] Pre-commit hooks will enforce linting/formatting/type checking
  - pre-commit framework with black, ruff, mypy hooks
- [x] CI pipeline configured with test coverage requirements
  - GitHub Actions workflow (or equivalent) runs tests with coverage check
- [x] Code review approval process defined
  - Branch protection requires PR approval
- [x] Performance regression testing planned
  - Integration tests measure file processing time
  - Benchmark tests for 100, 1000, 10000 file scenarios
- [x] Documentation requirements understood
  - README with installation and usage
  - --help comprehensive CLI documentation
  - Docstrings for all public functions

## Project Structure

### Documentation (this feature)

```text
specs/001-date-file-renamer/
├── spec.md              # Feature specification (already created)
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (date parsing libraries, CLI best practices)
├── data-model.md        # Phase 1 output (FileItem, DatePattern, RenameOperation entities)
├── quickstart.md        # Phase 1 output (installation and basic usage)
├── contracts/           # Phase 1 output (CLI interface contract)
│   └── cli-interface.md
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
datefilerenamer/            # Main application package
├── __init__.py
├── __main__.py          # Entry point for python -m datefilerenamer
├── cli.py               # CLI argument parsing and main command handler
├── models.py            # Data models: FileItem, DatePattern, RenameOperation, FolderScanResult
├── date_parser.py       # Date detection and parsing logic using dateutil
├── file_processor.py    # File scanning, filtering, and renaming operations
├── conflict_resolver.py # Filename conflict detection and resolution
└── logger.py            # Logging and progress output formatting

tests/
├── conftest.py          # Pytest fixtures and configuration
├── contract/            # CLI interface and output format tests
│   ├── test_cli_args.py
│   ├── test_output_format.py
│   └── test_error_messages.py
├── integration/         # End-to-end folder processing tests
│   ├── test_basic_rename.py
│   ├── test_preview_mode.py
│   ├── test_recursive_mode.py
│   └── test_conflict_resolution.py
└── unit/                # Unit tests for individual components
    ├── test_date_parser.py
    ├── test_file_processor.py
    ├── test_conflict_resolver.py
    └── test_models.py

pyproject.toml           # Project metadata and dependencies
README.md                # Installation and usage documentation
.pre-commit-config.yaml  # Pre-commit hooks configuration
.github/
└── workflows/
    └── ci.yml           # CI pipeline with tests and coverage
```

**Structure Decision**: Single Python project (Option 1) selected because this is a standalone CLI utility with no frontend/backend separation needed. All code organized in a single `datefilerenamer` package for simplicity and ease of distribution. Tests mirror the source structure with clear separation of contract, integration, and unit tests as required by constitution.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**Status**: ✅ No violations - All constitution requirements met without compromise

All requirements from the constitution check have been satisfied:
- Static analysis tools configured (black, ruff, mypy)
- TDD workflow confirmed with 80%+ coverage targets
- Error handling strategy comprehensive with custom exceptions
- CLI output format consistent and accessible
- Performance targets achievable with chosen technologies
- All quality gates defined and implementable

---

## Phase Summary

### Phase 0: Research ✅ Complete
- [x] Date parsing library selected: python-dateutil
- [x] CLI best practices researched: argparse + rich (optional)
- [x] Cross-platform file operations: pathlib
- [x] Multiple date handling: earliest chronological
- [x] Already-formatted detection: regex pattern
- [x] Conflict resolution: incremental suffix
- [x] Testing strategy: pytest with temp directories
- [x] Error handling: custom exceptions with logging
- [x] Symbolic link handling: follow links, track inodes to prevent circular loops
- [x] Performance monitoring: timing instrumentation for critical operations
- [x] Symbolic link handling: follow links, track inodes to prevent circular loops
- [x] Performance monitoring: timing instrumentation for critical operations

**Artifacts**: `research.md` (8 research tasks documented)

### Phase 1: Design & Contracts ✅ Complete
- [x] Data model designed: FileItem, DatePattern, RenameOperation, FolderScanResult
- [x] CLI interface contract defined: arguments, options, output format, exit codes
- [x] Quickstart guide created: installation, usage, examples, troubleshooting
- [x] Agent context updated: Python 3.11+, dateutil, pytest technologies

**Artifacts**: 
- `data-model.md` (4 entities with validation rules)
- `contracts/cli-interface.md` (complete CLI contract with examples)
- `quickstart.md` (comprehensive user guide)
- `.github/agents/copilot-instructions.md` (updated with technologies)

---

## Constitution Re-Check (Post-Design)

*Re-evaluating constitution compliance after Phase 1 design*

**I. Code Quality Standards** ✅
- Static analysis tooling confirmed (black, ruff, mypy)
- Function length enforceable via linting configuration
- Type annotations designed into all models
- Error handling patterns established

**II. Testing Standards (NON-NEGOTIABLE)** ✅
- Test structure designed: unit/integration/contract separation
- Coverage targets set: 80% minimum, 100% for critical paths
- TDD workflow: pytest fixtures for temp directories ready
- Fast feedback: unit tests use mocks, <10s target achievable

**III. User Experience Consistency** ✅
- CLI output format standardized
- Error message template defined: "ERROR: <desc> - <action>"
- Help documentation comprehensive (quickstart + --help)
- Progress indication: detailed per-file output

**IV. Performance Requirements** ✅
- File operations optimized: pathlib, atomic renames
- Performance targets validated: 100 files <10s achievable
- Already-formatted check optimized: regex before expensive parsing
- Memory efficiency: ~5MB for 10,000 files acceptable

**Quality Gates** ✅
- Pre-commit hooks specified
- CI pipeline structure defined
- Code review process established
- Performance benchmarks planned

---

## Ready for Implementation

**Status**: ✅ Planning phase complete - ready for `/speckit.tasks`

All planning artifacts generated:
- ✅ Technical context defined
- ✅ Constitution check passed
- ✅ Project structure specified
- ✅ Research completed (8 decisions documented)
- ✅ Data model designed (4 entities)
- ✅ CLI contract defined (complete interface spec)
- ✅ Quickstart guide created (user documentation)
- ✅ Agent context updated (technology stack)

**Next Command**: `/speckit.tasks` to generate detailed implementation tasks
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
