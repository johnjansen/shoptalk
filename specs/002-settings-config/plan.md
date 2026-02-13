# Implementation Plan: Settings Configuration Management

**Branch**: `002-settings-config` | **Date**: 2026-02-13 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/002-settings-config/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Add persistent configuration management to shoptalk CLI tool via TOML file at `~/.shoptalk/config.toml`. Users can set default values for model, temperature, max_tokens, and save_directory that persist across sessions. Default model is kimi-k2.5:cloud. CLI arguments override config file values. Settings can be inspected and reset via chat commands and CLI flags. Implementation uses Pydantic for validation and tomli/tomlkit for TOML parsing.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: pydantic (existing), tomli (read TOML), tomli-w or tomlkit (write TOML), pathlib (stdlib)
**Storage**: File-based TOML at `~/.shoptalk/config.toml`
**Testing**: None (prototype - Constitution Principle I)
**Target Platform**: CLI tool (macOS, Linux, Windows with Python 3.11+)
**Project Type**: Single project (src/)
**Performance Goals**: Config load must complete in <100ms, not block CLI startup
**Constraints**: Must fail fast on invalid config, no silent fallbacks
**Scale/Scope**: Single-user config, ~10 settings max, file size <1KB

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Prototype Requirements** (per ShopTalk Constitution v1.0.0):
- [X] One class per file architecture confirmed (Principle II) - Will create src/services/config_service.py with ConfigService class
- [X] All function signatures will include type hints (Principle III) - Pydantic models provide type safety
- [X] `uv` configured for dependency management (Principle IV) - pyproject.toml already uses uv
- [X] `ty` configured for type checking (Principle III) - Will run before commit
- [X] No test infrastructure required (Principle I - Prototype Velocity) - Manual validation only
- [X] No error handling framework required (Principle V - Fail Fast) - Invalid config will raise exceptions

**Notes**:
- Tests are NOT required for this prototype (Constitution Principle I)
- Error trapping is NOT required; code should fail fast (Constitution Principle V)
- Complexity justification NOT required for prototype features
- Config validation errors will bubble up to CLI entry point (__main__.py)

## Project Structure

### Documentation (this feature)

```text
specs/002-settings-config/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── checklists/
│   └── requirements.md  # Spec quality checklist (PASSED)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── models/
│   ├── config.py        # NEW: Config model (Settings Pydantic model)
│   ├── message.py       # Existing
│   ├── conversation.py  # Existing
│   └── agent_state.py   # Existing
├── services/
│   ├── config_service.py     # NEW: ConfigService class
│   ├── agent_service.py      # MODIFY: Use ConfigService
│   ├── ollama_client.py      # MODIFY: Accept config from ConfigService
│   └── persistence_service.py # Existing
├── cli/
│   ├── chat_interface.py     # MODIFY: Load config, add settings command
│   └── display.py            # MODIFY: Add display_settings() method
└── __main__.py               # MODIFY: Integrate config loading

# Note: No tests/ directory - this is a prototype (Constitution Principle I)
```

**Structure Decision**: Single project structure (src/) with existing architecture. Settings configuration is an extension to the current CLI tool, adding a new ConfigService in services/ and a Config model in models/. Integration points are __main__.py (load config before ChatInterface), ChatInterface (pass config, handle settings commands), and AgentService/OllamaClient (accept config values).

## Complexity Tracking

No constitutional violations. All requirements align with prototype principles.
