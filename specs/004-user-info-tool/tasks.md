# Tasks: User Info Tool

**Input**: Design documents from `/specs/004-user-info-tool/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Tests**: This is a PROTOTYPE project (Constitution Principle I: Prototype Velocity). NO tests are required or expected. Validation happens through manual experimentation and fail-fast behavior during development.

**Organization**: Tasks are grouped by user story to enable independent implementation and validation of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1)
- Include exact file paths in descriptions

## Path Conventions

- Single project structure: `src/` at repository root
- Existing tools directory: `src/tools/` (created in feature 003)

---

## Phase 1: Setup (Infrastructure)

**Purpose**: Verify tools directory exists (should already exist from feature 003)

- [X] T001 Verify src/tools/ directory exists (created in feature 003-datetime-tool)

**Checkpoint**: Tools directory structure ready (likely already complete from feature 003)

---

## Phase 2: User Story 1 - System User Information Retrieval (Priority: P1) 🎯 MVP

**Goal**: Enable agent to provide comprehensive system user information including username, home directory, OS type/version, hostname, and current working directory

**Independent Validation**: Ask agent "Who am I?" and verify response includes all 6 fields (username, home_directory, os_type, os_version, hostname, current_directory) matching system configuration

### Implementation for User Story 1

- [X] T002 [US1] Create UserInfoTool class skeleton in src/tools/user_info_tool.py with execute() method
- [X] T003 [US1] Implement username retrieval using getpass.getuser() in UserInfoTool.execute()
- [X] T004 [US1] Implement home directory retrieval using pathlib.Path.home() in UserInfoTool.execute()
- [X] T005 [US1] Implement OS type retrieval using platform.system() in UserInfoTool.execute()
- [X] T006 [US1] Implement OS version retrieval using platform.release() in UserInfoTool.execute()
- [X] T007 [US1] Implement hostname retrieval using socket.gethostname() in UserInfoTool.execute()
- [X] T008 [US1] Implement current directory retrieval using os.getcwd() in UserInfoTool.execute()
- [X] T009 [US1] Combine all fields into dict[str, str] return value in UserInfoTool.execute()
- [X] T010 [US1] Add type hints to UserInfoTool class (execute() returns dict[str, str])
- [X] T011 [US1] Update src/tools/__init__.py to export UserInfoTool
- [X] T012 [US1] Register UserInfoTool with agent service in src/services/agent_service.py or src/__main__.py
- [X] T013 [US1] Update agent to recognize user-info queries ("Who am I?", "What's my username?", etc.)

**Checkpoint**: UserInfoTool functional and integrated with agent. User can ask "Who am I?" and get comprehensive system info.

---

## Phase 3: Polish & Validation

**Purpose**: Final validation and documentation

- [X] T014 Manual validation: Ask agent "Who am I?" and verify all 6 fields present
- [X] T015 Manual validation: Ask agent "What is my username?" and verify username accuracy
- [X] T016 Manual validation: Ask agent "What is my home directory?" and verify path accuracy
- [X] T017 Manual validation: Ask agent "What operating system am I using?" and verify OS info accuracy
- [X] T018 Manual validation: Ask agent "What is my hostname?" and verify hostname accuracy
- [X] T019 Manual validation: Ask agent "What is my current directory?" and verify directory accuracy
- [X] T020 Manual validation: Verify all fields match system commands (whoami, echo $HOME, uname, hostname, pwd)
- [X] T021 Manual validation: Verify execution time (<50ms) using Python time.perf_counter()
- [X] T022 Run ty type checker to verify all type hints are correct
- [X] T023 Verify UserInfoTool follows one-class-per-file principle (Constitution Principle II)

**Checkpoint**: All success criteria validated (SC-001 through SC-004)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - verify existing infrastructure
- **User Story 1 (Phase 2)**: Depends on Setup completion (needs src/tools/ directory)
- **Polish (Phase 3)**: Depends on User Story 1 completion

### Within User Story 1

Sequential execution order:
1. T002: Create UserInfoTool class skeleton
2. T003-T008: Implement individual field retrievals (can be parallel)
3. T009: Combine fields into dict (requires T003-T008)
4. T010: Add type hints (parallel with T003-T009)
5. T011: Update __init__.py (requires T002)
6. T012-T013: Integrate with agent (requires T002-T011 complete)

### Parallel Opportunities

- T003-T008 can be done in parallel (different system queries, same file)
- T010 can be done in parallel with T003-T009 (type hints)
- T014-T021 (manual validation tasks) can be done in parallel
- T022-T023 (verification tasks) can be done in parallel

---

## Parallel Example: User Story 1 Core Implementation

```bash
# These tasks can be worked on in parallel:
Task T003: "Implement username retrieval using getpass.getuser()"
Task T004: "Implement home directory retrieval using pathlib.Path.home()"
Task T005: "Implement OS type retrieval using platform.system()"
Task T006: "Implement OS version retrieval using platform.release()"
Task T007: "Implement hostname retrieval using socket.gethostname()"
Task T008: "Implement current directory retrieval using os.getcwd()"

# Then these integration tasks:
Task T012: "Register UserInfoTool with agent service"
Task T013: "Update agent query recognition for user-info queries"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001)
2. Complete Phase 2: User Story 1 (T002-T013)
3. **STOP and VALIDATE**: Test UserInfoTool independently (T014-T021)
4. Type check and verify (T022-T023)
5. Deploy/demo if ready

### Single Story Feature

This feature has only one user story (P1 MVP), so implementation is straightforward:

1. **Setup** → Verify tools infrastructure (likely already exists)
2. **Implement** → Build UserInfoTool gathering 6 system fields
3. **Validate** → Manual testing of all 6 fields
4. **Done** → Feature complete

No incremental delivery needed - the entire feature IS the MVP.

---

## Detailed Task Descriptions

### T001: Verify src/tools/ directory exists

```bash
ls -la src/tools/
# Should show: datetime_tool.py and __init__.py (from feature 003)
```

**Why**: Ensures tools directory created in feature 003 is present
**Validates**: Directory exists at src/tools/

---

### T002: Create UserInfoTool class skeleton

```python
# src/tools/user_info_tool.py
"""User info tool for providing system user information."""

import os
import getpass
import socket
from pathlib import Path
from platform import system, release


class UserInfoTool:
    """Tool that provides current system user and environment information."""

    def execute(self) -> dict[str, str]:
        """Returns current user and system information."""
        # TODO: Implement
        pass
```

**Why**: Establishes class structure following one-class-per-file principle
**Validates**: File exists, class defined, method signature present

---

### T003-T008: Implement field retrievals

```python
def execute(self) -> dict[str, str]:
    """Returns current user and system information.

    Returns:
        dict[str, str]: Dictionary with keys:
            username, home_directory, os_type, os_version, hostname, current_directory
    """
    username = getpass.getuser()
    home_directory = str(Path.home())
    os_type = system()
    os_version = release()
    hostname = socket.gethostname()
    current_directory = os.getcwd()

    return {
        "username": username,
        "home_directory": home_directory,
        "os_type": os_type,
        "os_version": os_version,
        "hostname": hostname,
        "current_directory": current_directory
    }
```

**Why**: Core functionality - gathers all 6 system info fields
**Validates**: Returns dict with 6 keys, all values are strings

---

### T010: Add type hints

Ensure all methods have complete type annotations:
- `execute(self) -> dict[str, str]`
- Import statements for types

**Why**: Constitution Principle III (Type Safety via ty)
**Validates**: `ty` passes with zero errors

---

### T011: Update __init__.py

```python
# src/tools/__init__.py
"""Agent tools for ShopTalk."""

from src.tools.datetime_tool import DateTimeTool
from src.tools.user_info_tool import UserInfoTool

__all__ = ["DateTimeTool", "UserInfoTool"]
```

**Why**: Makes UserInfoTool importable from tools package
**Validates**: Can import from src.tools

---

### T012-T013: Register with agent service

Update agent service to include UserInfoTool in available tools and recognize user-info queries.

**Why**: Makes tool accessible to agent for execution
**Validates**: Agent can call user_info tool when prompted

---

### T014-T021: Manual validation

Test each acceptance scenario from spec.md:
1. Ask "Who am I?" → verify all 6 fields returned
2. Ask "What is my username?" → verify username
3. Ask "What is my home directory?" → verify home path
4. Ask "What operating system am I using?" → verify OS info
5. Ask "What is my hostname?" → verify hostname
6. Ask "What is my current directory?" → verify current path
7. Compare with shell commands (whoami, hostname, pwd, etc.)
8. Verify execution time (<50ms)

**Why**: Validates all success criteria (SC-001 through SC-004)
**Validates**: Feature meets all requirements

---

### T022-T023: Type checking and structure verification

Run `ty` and verify Constitution compliance:
- One class per file ✓
- Type hints on all methods ✓
- No error handling (fail fast) ✓

**Why**: Constitution compliance before completion
**Validates**: All gates pass

---

## Notes

- Total tasks: 23 (13 implementation, 10 validation/polish)
- Estimated time: 2-3 hours for experienced developer
- No external dependencies (Python stdlib only)
- No tests required (prototype - Constitution Principle I)
- No error handling required (fail fast - Constitution Principle V)
- Single user story makes this a straightforward implementation
- MVP = complete feature (no incremental delivery needed)
- Similar pattern to feature 003 (datetime-tool) but with more fields

## Task Summary by Phase

- **Phase 1 (Setup)**: 1 task
- **Phase 2 (User Story 1)**: 12 tasks
- **Phase 3 (Polish)**: 10 tasks
- **Total**: 23 tasks

## Parallel Opportunities

- Phase 1: T001 standalone verification
- Phase 2: T003-T008 can be parallel (6 field implementations), T010 parallel with those
- Phase 3: T014-T021 all parallel (8 validation tasks), T022-T023 parallel

**Maximum parallelization**: 6 concurrent tasks (during Phase 2 field implementations)
