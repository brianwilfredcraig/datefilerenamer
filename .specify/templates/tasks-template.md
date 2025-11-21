---

description: "Task list template for feature implementation"
---

# Tasks: [FEATURE NAME]

**Input**: Design documents from `/specs/[###-feature-name]/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Constitution Compliance**: This feature MUST adhere to all principles defined in `.specify/memory/constitution.md`:
- **Code Quality**: Type annotations, error handling, code review, max 50 lines per function
- **Testing Standards (NON-NEGOTIABLE)**: TDD mandatory - tests written first, 80% coverage minimum, Red-Green-Refactor cycle
- **UX Consistency**: Design system usage, WCAG 2.1 AA compliance, consistent patterns
- **Performance**: API <500ms p95, page load <2s on 3G, optimized queries and assets

**Tests**: Tests are MANDATORY per Constitution Principle II (Testing Standards). All tasks MUST follow TDD: write tests → ensure failure → implement → verify pass.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

<!-- 
  ============================================================================
  IMPORTANT: The tasks below are SAMPLE TASKS for illustration purposes only.
  
  The /speckit.tasks command MUST replace these with actual tasks based on:
  - User stories from spec.md (with their priorities P1, P2, P3...)
  - Feature requirements from plan.md
  - Entities from data-model.md
  - Endpoints from contracts/
  
  Tasks MUST be organized by user story so each story can be:
  - Implemented independently
  - Tested independently
  - Delivered as an MVP increment
  
  DO NOT keep these sample tasks in the generated tasks.md file.
  ============================================================================
-->

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project structure per implementation plan
- [ ] T002 Initialize [language] project with [framework] dependencies
- [ ] T003 [P] Configure linting and formatting tools (Constitution: Code Quality Standards)
- [ ] T004 [P] Configure type checking (Constitution: Code Quality Standards)
- [ ] T005 [P] Setup testing framework with coverage reporting (Constitution: Testing Standards)
- [ ] T006 [P] Configure pre-commit hooks for quality gates (Constitution: Quality Gates)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

Examples of foundational tasks (adjust based on your project):

- [ ] T007 Setup database schema and migrations framework
- [ ] T008 [P] Implement authentication/authorization framework
- [ ] T009 [P] Setup API routing and middleware structure
- [ ] T010 Create base models/entities that all stories depend on
- [ ] T011 Configure error handling and logging infrastructure (Constitution: Code Quality Standards)
- [ ] T012 Setup environment configuration management
- [ ] T013 [P] Implement design system/tokens (Constitution: UX Consistency)
- [ ] T014 [P] Setup performance monitoring instrumentation (Constitution: Performance Requirements)
- [ ] T015 [P] Configure accessibility testing tools (Constitution: UX Consistency - WCAG 2.1 AA)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - [Title] (Priority: P1) 🎯 MVP

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 1 (MANDATORY per Constitution Principle II) ⚠️

> **CONSTITUTION REQUIREMENT**: Tests MUST be written FIRST and MUST FAIL before implementation (TDD Red-Green-Refactor cycle)

- [ ] T016 [P] [US1] Contract test for [endpoint] in tests/contract/test_[name].py (Write FIRST, verify FAILS)
- [ ] T017 [P] [US1] Integration test for [user journey] in tests/integration/test_[name].py (Write FIRST, verify FAILS)
- [ ] T018 [P] [US1] Unit tests for [component/service] in tests/unit/test_[name].py (Write FIRST, verify FAILS)

### Implementation for User Story 1

> **TDD Cycle**: For each implementation task, verify tests FAIL → implement → verify tests PASS

- [ ] T019 [P] [US1] Create [Entity1] model in src/models/[entity1].py (with type annotations per Constitution)
- [ ] T020 [P] [US1] Create [Entity2] model in src/models/[entity2].py (with type annotations per Constitution)
- [ ] T021 [US1] Implement [Service] in src/services/[service].py (depends on T019, T020; max 50 lines per function)
- [ ] T022 [US1] Implement [endpoint/feature] in src/[location]/[file].py
- [ ] T023 [US1] Add validation and error handling (Constitution: all error paths must be handled)
- [ ] T024 [US1] Add logging and performance instrumentation (Constitution: Performance Requirements)
- [ ] T025 [US1] Verify accessibility compliance for UI components (Constitution: WCAG 2.1 AA)
- [ ] T026 [US1] Verify test coverage meets 80% minimum (Constitution: Testing Standards)
- [ ] T027 [US1] Run performance benchmarks (Constitution: <500ms p95 API, <2s page load)

**Checkpoint**: At this point, User Story 1 should be fully functional, tested (80%+ coverage), and constitution-compliant

---

## Phase 4: User Story 2 - [Title] (Priority: P2)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 2 (MANDATORY per Constitution Principle II) ⚠️

> **CONSTITUTION REQUIREMENT**: Tests MUST be written FIRST and MUST FAIL before implementation

- [ ] T028 [P] [US2] Contract test for [endpoint] in tests/contract/test_[name].py (Write FIRST, verify FAILS)
- [ ] T029 [P] [US2] Integration test for [user journey] in tests/integration/test_[name].py (Write FIRST, verify FAILS)
- [ ] T030 [P] [US2] Unit tests for [component/service] in tests/unit/test_[name].py (Write FIRST, verify FAILS)

### Implementation for User Story 2

> **TDD Cycle**: Verify tests FAIL → implement → verify tests PASS

- [ ] T031 [P] [US2] Create [Entity] model in src/models/[entity].py (with type annotations)
- [ ] T032 [US2] Implement [Service] in src/services/[service].py (max 50 lines per function)
- [ ] T033 [US2] Implement [endpoint/feature] in src/[location]/[file].py
- [ ] T034 [US2] Add validation and error handling (all error paths)
- [ ] T035 [US2] Integrate with User Story 1 components (if needed)
- [ ] T036 [US2] Verify accessibility and UX consistency
- [ ] T037 [US2] Verify test coverage meets 80% minimum
- [ ] T038 [US2] Run performance benchmarks

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently and meet constitution standards

---

## Phase 5: User Story 3 - [Title] (Priority: P3)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 3 (MANDATORY per Constitution Principle II) ⚠️

> **CONSTITUTION REQUIREMENT**: Tests MUST be written FIRST and MUST FAIL before implementation

- [ ] T039 [P] [US3] Contract test for [endpoint] in tests/contract/test_[name].py (Write FIRST, verify FAILS)
- [ ] T040 [P] [US3] Integration test for [user journey] in tests/integration/test_[name].py (Write FIRST, verify FAILS)
- [ ] T041 [P] [US3] Unit tests for [component/service] in tests/unit/test_[name].py (Write FIRST, verify FAILS)

### Implementation for User Story 3

> **TDD Cycle**: Verify tests FAIL → implement → verify tests PASS

- [ ] T042 [P] [US3] Create [Entity] model in src/models/[entity].py (with type annotations)
- [ ] T043 [US3] Implement [Service] in src/services/[service].py (max 50 lines per function)
- [ ] T044 [US3] Implement [endpoint/feature] in src/[location]/[file].py
- [ ] T045 [US3] Add validation and error handling (all error paths)
- [ ] T046 [US3] Verify accessibility and UX consistency
- [ ] T047 [US3] Verify test coverage meets 80% minimum
- [ ] T048 [US3] Run performance benchmarks

**Checkpoint**: All user stories should now be independently functional and constitution-compliant

---

[Add more user story phases as needed, following the same pattern]

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final constitution compliance verification

- [ ] TXXX [P] Documentation updates in docs/ (Constitution: all public APIs documented)
- [ ] TXXX Code cleanup and refactoring (Constitution: Code Quality Standards)
- [ ] TXXX Performance optimization across all stories (Constitution: verify <500ms p95, <2s page load)
- [ ] TXXX [P] Final code review pass (Constitution: peer review required)
- [ ] TXXX Security hardening (Constitution: input validation, encryption)
- [ ] TXXX Accessibility audit across all features (Constitution: WCAG 2.1 AA compliance)
- [ ] TXXX Final test coverage verification (Constitution: 80% minimum, 100% critical paths)
- [ ] TXXX Run quickstart.md validation
- [ ] TXXX Static analysis and linting pass with zero warnings (Constitution: Quality Gates)
- [ ] TXXX Performance benchmarking final report (Constitution: Performance Requirements)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
Task: "Contract test for [endpoint] in tests/contract/test_[name].py"
Task: "Integration test for [user journey] in tests/integration/test_[name].py"

# Launch all models for User Story 1 together:
Task: "Create [Entity1] model in src/models/[entity1].py"
Task: "Create [Entity2] model in src/models/[entity2].py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
