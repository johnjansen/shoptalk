# Feature Specification: Settings Configuration Management

**Feature Branch**: `002-settings-config`
**Created**: 2026-02-13
**Status**: Draft
**Input**: User description: "settings should be stored in a toml file at the users home directory in a .shoptalk directory"

## User Scenarios

### User Story 1 - Persistent Default Settings (Priority: P1) 🎯 MVP

Users want to set their preferred model, temperature, and other options once and have them remembered across sessions, rather than typing the same command-line arguments every time they launch shoptalk.

**Why this priority**: Core configuration management is the foundation for all settings features. Without persistent settings, users must specify options on every launch, creating friction. This story delivers immediate value by eliminating repetitive CLI arguments.

**Independent Validation**: Can be validated by setting values in ~/.shoptalk/config.toml, launching shoptalk without CLI args, and verifying the configured defaults are used (check model name in welcome message).

**Acceptance Scenarios**:

1. **Given** no ~/.shoptalk/config.toml exists, **When** user launches shoptalk for the first time, **Then** ~/.shoptalk/ directory is created and config.toml is initialized with default values (model: kimi-k2.5:cloud, temperature: 0.7, max_tokens: 1000)
2. **Given** config.toml exists with model=mistral, **When** user launches shoptalk without --model flag, **Then** shoptalk uses mistral model
3. **Given** config.toml exists with temperature=0.9, **When** user launches shoptalk without --temperature flag, **Then** shoptalk uses temperature 0.9
4. **Given** config.toml contains invalid TOML syntax, **When** user launches shoptalk, **Then** shoptalk fails fast with clear error message showing file path and parse error

---

### User Story 2 - CLI Override Priority (Priority: P2)

Users want the flexibility to temporarily override their configured defaults using command-line arguments without editing the config file, for one-off experiments or special use cases.

**Why this priority**: While persistent defaults (P1) reduce friction for typical usage, users occasionally need different settings for specific sessions (e.g., trying a new model, adjusting temperature for creative vs factual tasks). CLI override preserves flexibility without requiring config file edits.

**Independent Validation**: Can be validated by setting model=llama2 in config.toml, launching with --model mistral, and verifying mistral is used (check welcome message model name).

**Acceptance Scenarios**:

1. **Given** config.toml has model=llama2 and temperature=0.7, **When** user launches with --model mistral --temperature 0.9, **Then** shoptalk uses mistral at 0.9 temperature (CLI args win)
2. **Given** config.toml has model=llama2, **When** user launches with only --temperature 0.9, **Then** shoptalk uses llama2 (from config) at 0.9 temperature (from CLI)
3. **Given** config.toml exists, **When** user launches with --max-tokens 2000, **Then** config values are used except max_tokens which uses CLI value

---

### User Story 3 - Settings Inspection and Reset (Priority: P3)

Users want to view their current settings, understand where values come from (config vs CLI vs defaults), and reset to defaults when needed.

**Why this priority**: Once users have persistent settings (P1) and CLI overrides (P2), they need visibility into active configuration and the ability to reset when things go wrong. This is quality-of-life rather than core functionality.

**Independent Validation**: Can be validated by running `shoptalk --show-settings` to display current configuration, and `shoptalk --reset-config` to restore defaults, then verifying ~/.shoptalk/config.toml contains default values.

**Acceptance Scenarios**:

1. **Given** shoptalk is launched, **When** user types "settings" command in chat, **Then** shoptalk displays current settings (model, temperature, max_tokens, save_directory) with source indicators (config file / CLI override / default)
2. **Given** user launches with --show-settings flag, **When** startup completes, **Then** shoptalk displays effective settings and exits
3. **Given** user launches with --reset-config flag, **When** startup completes, **Then** ~/.shoptalk/config.toml is overwritten with default values and confirmation message is displayed
4. **Given** config.toml has custom values, **When** user types "reset settings" command in chat, **Then** settings are reset to defaults, confirmation is displayed, but session continues with current values (reset takes effect on next launch)

---

### Edge Cases

- What happens when ~/.shoptalk directory exists but is a file not a directory? (Expected to fail fast with clear error)
- What happens when config.toml has invalid temperature value (e.g., 5.0 when valid range is 0.0-2.0)? (Expected to fail fast at startup with validation error)
- What happens when config.toml specifies a model that doesn't exist in Ollama? (Expected to fail at first LLM call with clear error about missing model)
- What happens when user has no write permissions to ~/.shoptalk/? (Expected to fail when attempting to create directory with permission error)
- What happens when config.toml exists but is empty? (Expected to use defaults, treating empty file as "no config")
- What happens when config.toml has extra unknown fields? (Ignore unknown fields per TOML/Pydantic behavior)

## Requirements

### Functional Requirements

- **FR-001**: System MUST store settings in TOML format at `~/.shoptalk/config.toml`
- **FR-002**: System MUST create `~/.shoptalk/` directory on first run if it doesn't exist
- **FR-003**: System MUST initialize config.toml with default values on first run (model: kimi-k2.5:cloud, temperature: 0.7, max_tokens: 1000, save_directory: .conversations)
- **FR-004**: System MUST load settings from config.toml on startup before processing CLI arguments
- **FR-005**: Command-line arguments MUST override config file values (priority: CLI > config file > defaults)
- **FR-006**: System MUST validate temperature range (0.0-2.0) when loading from config file
- **FR-007**: System MUST validate max_tokens is positive integer when loading from config file
- **FR-008**: System MUST expand `~` in file paths from config.toml to user's home directory
- **FR-009**: System MUST fail fast with descriptive error if config.toml contains invalid TOML syntax
- **FR-010**: System MUST support "settings" chat command to display current configuration in session
- **FR-011**: System MUST support --show-settings CLI flag to display effective settings and exit
- **FR-012**: System MUST support --reset-config CLI flag to restore default configuration
- **FR-013**: System MUST ignore unknown fields in config.toml (forward compatibility)

### Key Entities

- **Settings**: Configuration container with fields: model (str), temperature (float 0.0-2.0), max_tokens (int > 0), save_directory (path str)
- **Config File**: TOML file at ~/.shoptalk/config.toml containing Settings fields
- **Config Directory**: ~/.shoptalk/ directory containing config.toml and potentially other files

## Success Criteria

### Measurable Outcomes

- **SC-001**: Settings persist across sessions without user intervention - user can set model=mistral in config.toml, launch shoptalk multiple times, and mistral is used each time
- **SC-002**: CLI arguments override config file values - user with model=llama2 in config can launch with --model mistral and mistral is used for that session
- **SC-003**: Invalid config file settings fail fast at startup with clear error messages indicating file path and validation error
- **SC-004**: First-time users get working defaults without manual config file creation - ~/.shoptalk/ directory and config.toml are created automatically on first launch

## Assumptions

- Users understand TOML syntax or will use default config without manual editing
- Home directory path (~/) is resolvable on the user's system
- User has write permissions to their home directory
- Settings values are validated at load time, not at use time (fail fast at startup)
- Config file is read-only after load (changes require restart to take effect)
- Default save_directory (.conversations) is relative to CWD, not to config file location

## Dependencies

- Python standard library: `pathlib.Path.home()` for ~ expansion, `pathlib.Path.mkdir(parents=True, exist_ok=True)` for directory creation
- TOML library: Need to add `tomli` (read) and `tomli-w` or `tomlkit` (write) to dependencies
- Existing: Pydantic for Settings model validation
- Existing: argparse for CLI argument parsing (need to integrate config file loading before argparse results are applied)

## Out of Scope

- GUI or TUI for editing config file (users edit ~/.shoptalk/config.toml manually with text editor)
- Config file migration or versioning (if config structure changes, users must manually update)
- Per-project config files (.shoptalk in current directory) - only user-level config supported
- Environment variable overrides (only config file and CLI args)
- Config file watching for live reload during session (changes require restart)
- Encryption or obfuscation of config file (plain text TOML)
