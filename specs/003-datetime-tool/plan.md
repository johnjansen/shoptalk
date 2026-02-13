# Implementation Plan: DateTime Tool

**Branch**: `003-datetime-tool` | **Date**: 2026-02-13 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/003-datetime-tool/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Add a datetime tool that provides the current date and time in ISO8601 format when called by the agent. Uses Python's standard library `datetime` module with UTC timezone. Returns timestamps like "2026-02-13T22:30:45.123456Z" with microsecond precision. No external dependencies required.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Python standard library `datetime` module only
**Storage**: N/A (stateless tool)
**Testing**: None (prototype - Constitution Principle I)
**Target Platform**: CLI (cross-platform: macOS, Linux, Windows)
**Project Type**: Single project
**Performance Goals**: <10ms execution time (near-instantaneous)
**Constraints**: Must return ISO8601 format with UTC timezone (Z suffix), microsecond precision
**Scale/Scope**: Single tool class, ~50 lines of code total

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Prototype Requirements** (per ShopTalk Constitution v1.0.0):
- [X] One class per file architecture confirmed (Principle II) - DateTimeTool in `src/tools/datetime_tool.py`
- [X] All function signatures will include type hints (Principle III) - All methods type-annotated
- [X] `uv` configured for dependency management (Principle IV) - Already configured in project
- [X] `ty` configured for type checking (Principle III) - Already configured in project
- [X] No test infrastructure required (Principle I - Prototype Velocity) - No tests needed
- [X] No error handling framework required (Principle V - Fail Fast) - Let datetime exceptions bubble up

**Notes**:
- Tests are NOT required for this prototype (Constitution Principle I)
- Error trapping is NOT required; code should fail fast if system clock unavailable (Constitution Principle V)
- Complexity justification NOT required for prototype features
- All Constitution gates PASS - ready for implementation

## Project Structure

### Documentation (this feature)

```text
specs/003-datetime-tool/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── spec.md              # Feature specification
└── checklists/
    └── requirements.md  # Specification validation checklist
```

### Source Code (repository root)

```text
src/
├── models/              # Existing: Pydantic models
├── services/            # Existing: Business logic services
├── cli/                 # Existing: CLI interface and display
├── tools/               # NEW: Agent tools directory
│   └── datetime_tool.py # NEW: DateTimeTool class
└── __main__.py          # Existing: Entry point (register new tool)
```

**Structure Decision**: Using existing single-project structure under `src/`. Adding new `src/tools/` directory to organize agent tools (datetime, file operations, etc.). Follows one-class-per-file principle with `DateTimeTool` in `datetime_tool.py`.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. All Constitution requirements satisfied.
