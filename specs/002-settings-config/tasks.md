# Tasks: Settings Configuration Management

**Input**: Design documents from `/specs/002-settings-config/`
**Prerequisites**: plan.md (required), spec.md (required), data-model.md, research.md, quickstart.md

**Tests**: This is a PROTOTYPE project (Constitution Principle I: Prototype Velocity). NO tests are required or expected. Validation happens through manual experimentation and fail-fast behavior during development.

**Organization**: Tasks are grouped by user story to enable independent implementation and validation of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/` at repository root
- Paths shown below use single project structure per plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Add TOML dependencies and update project configuration

- [X] T001 Add tomli dependency to pyproject.toml (version: >=2.0.0) for TOML parsing
- [X] T002 Add tomli-w dependency to pyproject.toml (version: >=1.0.0) for TOML writing
- [X] T003 Run uv sync to install new dependencies (tomli, tomli-w) and update uv.lock file

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core config infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 [P] Create src/models/config.py with Config Pydantic model (fields: model, temperature with Field(ge=0.0, le=2.0), max_tokens with Field(gt=0), save_directory)
- [X] T005 Create src/services/config_service.py with ConfigService class (methods: __init__, load_config, save_config, reset_config, merge_cli_args)
- [X] T006 Implement load_config() method in ConfigService that checks if ~/.shoptalk/config.toml exists, creates directory and default config if missing, loads and validates existing config with Pydantic
- [X] T007 Implement save_config() method in ConfigService that serializes Config to TOML using tomli_w.dumps() and writes to ~/.shoptalk/config.toml
- [X] T008 Implement reset_config() method in ConfigService that creates default Config instance and calls save_config()

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Persistent Default Settings (Priority: P1) 🎯 MVP

**Goal**: Enable users to set preferences once in ~/.shoptalk/config.toml and have them remembered across sessions

**Independent Validation**: Create ~/.shoptalk/config.toml with model=mistral, launch shoptalk without CLI args, verify welcome message shows "Using model: mistral"

### Implementation for User Story 1

- [X] T009 [US1] Update src/__main__.py to create ConfigService instance and call load_config() before argparse (store config in variable)
- [X] T010 [US1] Update src/__main__.py to pass config values (model_name, temperature, max_tokens) to ChatInterface.__init__ instead of argparse values directly
- [X] T011 [US1] Update src/cli/chat_interface.py __init__ to accept config parameters (model_name, temperature, max_tokens) and store config reference for later use
- [X] T012 [US1] Update src/services/agent_service.py __init__ to accept and use config values (model, temperature, max_tokens) when initializing OllamaClient
- [X] T013 [US1] Update src/services/ollama_client.py __init__ to accept model_name parameter and store as instance variable (use in generate/chat calls)
- [X] T014 [US1] Update src/services/persistence_service.py to use config.save_directory when constructing conversation file paths (if config passed to __init__)
- [ ] T015 [US1] Manual validation: Delete ~/.shoptalk/config.toml, launch shoptalk, verify directory and config file are created with default values
- [ ] T016 [US1] Manual validation: Edit ~/.shoptalk/config.toml to set model=mistral and temperature=0.9, launch shoptalk, verify settings are used (check welcome message and agent responses)
- [ ] T017 [US1] Manual validation: Create ~/.shoptalk/config.toml with invalid TOML syntax (missing quote), launch shoptalk, verify clear error message with file path

**Checkpoint**: At this point, User Story 1 should be fully functional and manually validatable (persistent settings work)

---

## Phase 4: User Story 2 - CLI Override Priority (Priority: P2)

**Goal**: Enable users to temporarily override config file values using command-line arguments for one-off experiments

**Independent Validation**: Set model=llama2 in config.toml, launch with --model mistral, verify welcome message shows "Using model: mistral" (CLI override wins)

### Implementation for User Story 2

- [X] T018 [US2] Implement merge_cli_args() method in ConfigService that takes Config and dict of CLI args, filters out None values, merges non-None values over config, returns new Config instance
- [X] T019 [US2] Update src/__main__.py to call config_service.merge_cli_args(config, vars(args)) after argparse to merge CLI overrides
- [X] T020 [US2] Update src/__main__.py to use merged config values when passing to ChatInterface.__init__
- [ ] T021 [US2] Manual validation: Set model=llama2 in config.toml, launch with --model mistral --temperature 0.9, verify mistral and 0.9 are used (CLI wins)
- [ ] T022 [US2] Manual validation: Set model=llama2 and temperature=0.8 in config.toml, launch with only --model mistral, verify mistral is used but temperature=0.8 from config (partial override)

**Checkpoint**: CLI override working - config file provides defaults, CLI args override specific values

---

## Phase 5: User Story 3 - Settings Inspection and Reset (Priority: P3)

**Goal**: Enable users to view current settings with source indicators and reset to defaults when needed

**Independent Validation**: Launch shoptalk, type "settings" command, see table showing all settings with source (config file / CLI / default)

### Implementation for User Story 3

- [X] T023 [P] [US3] Update src/cli/chat_interface.py to store full Config object as instance variable (not just individual values) for settings display
- [X] T024 [P] [US3] Create display_settings() method in src/cli/display.py that takes Config object and source dict, displays rich Table with setting name, value, and source columns
- [X] T025 [US3] Add "settings" command detection in ChatInterface.run() input loop (after "save" command check) that calls display.display_settings()
- [X] T026 [US3] Add --show-settings CLI flag to argparse in src/__main__.py that displays effective settings using display.display_settings() and exits before launching chat
- [X] T027 [US3] Add --reset-config CLI flag to argparse in src/__main__.py that calls config_service.reset_config(), displays confirmation with file path, and exits
- [X] T028 [US3] Add "reset settings" command detection in ChatInterface.run() input loop that calls config_service.reset_config() and displays confirmation (note: takes effect on next launch)
- [ ] T029 [US3] Manual validation: Launch shoptalk, type "settings", verify table shows all 4 settings (model, temperature, max_tokens, save_directory) with source indicators
- [ ] T030 [US3] Manual validation: Launch with --show-settings flag, verify settings are displayed and tool exits without entering chat
- [ ] T031 [US3] Manual validation: Edit config.toml to custom values, launch with --reset-config, verify config.toml is overwritten with defaults and confirmation message is shown
- [ ] T032 [US3] Manual validation: In chat session, type "reset settings", verify confirmation message, exit and relaunch, verify defaults are used

**Checkpoint**: All user stories should now be independently functional (persistent settings, CLI override, settings inspection/reset all working)

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final validation

- [X] T033 [P] Update src/cli/chat_interface.py help command text to include "settings" and "reset settings" commands
- [X] T034 Run ty type checker on src/models/config.py to verify type hints compliance (Constitution Principle III)
- [X] T035 Run ty type checker on src/services/config_service.py to verify type hints compliance
- [X] T036 Run uv sync to ensure uv.lock is up to date with all dependencies (tomli, tomli-w)
- [ ] T037 Manual validation: Run complete user journey for User Story 1 (persistent settings) and verify success criteria from spec.md
- [ ] T038 Manual validation: Run complete user journey for User Story 2 (CLI override) and verify success criteria from spec.md
- [ ] T039 Manual validation: Run complete user journey for User Story 3 (settings inspection/reset) and verify success criteria from spec.md
- [ ] T040 Manual validation: Test edge cases from spec.md (invalid temperature, invalid TOML syntax, empty config file, unknown fields)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Extends US1 integration in __main__.py but US1 need not be complete
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Extends ChatInterface and DisplayService but US1/US2 need not be complete

### Within Each User Story

- Models before services
- Services before CLI integration
- Core implementation before manual validation
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks can run in parallel (T001-T002)
- Foundational model and service can start in parallel (T004 can run while T005 starts, but T006-T008 depend on T005)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Within Phase 6 Polish, type checking tasks can run in parallel (T034-T035)

---

## Parallel Example: Foundational Models

```bash
# Launch foundational components together:
Task: "Create Config model in src/models/config.py"
Task: "Create ConfigService class in src/services/config_service.py"

# Then proceed to method implementations
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T008) - CRITICAL
3. Complete Phase 3: User Story 1 (T009-T017)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Manually verify: persistent settings work, config file auto-creation works, invalid config fails fast

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Manual validation → MVP working! (persistent settings eliminate repetitive CLI args)
3. Add User Story 2 → Manual validation → CLI override working (flexibility for experiments)
4. Add User Story 3 → Manual validation → Settings inspection/reset working (visibility and troubleshooting)
5. Polish phase → Final validation

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (__main__.py, chat_interface.py, agent_service.py integration)
   - Developer B: User Story 2 (merge_cli_args implementation in ConfigService)
   - Developer C: User Story 3 (display_settings, settings commands)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and manually validatable
- No automated tests required (Constitution Principle I: Prototype Velocity)
- Commit after each task or logical group
- Stop at any checkpoint to manually validate story independently
- Type checking with ty required before any commit (Constitution Principle III)
- All dependencies managed via uv (Constitution Principle IV)
- Let errors bubble up, no defensive coding (Constitution Principle V: Fail Fast)
- Config validation errors should fail fast at startup with clear messages

---

## Task Count Summary

- **Phase 1 (Setup)**: 3 tasks
- **Phase 2 (Foundational)**: 5 tasks (BLOCKING)
- **Phase 3 (US1 - MVP)**: 9 tasks (5 implementation + 4 validation)
- **Phase 4 (US2)**: 5 tasks (3 implementation + 2 validation)
- **Phase 5 (US3)**: 10 tasks (6 implementation + 4 validation)
- **Phase 6 (Polish)**: 8 tasks (4 type checking/sync + 4 validation)
- **Total**: 40 tasks

**Parallel Opportunities**: 3 tasks can run in parallel (T001-T002 in Setup, T004-T005 in Foundational, T023-T024 in US3, T034-T035 in Polish)

**MVP Scope**: User Story 1 (T001-T017) = 17 tasks delivers immediate value (persistent settings without CLI arguments)
