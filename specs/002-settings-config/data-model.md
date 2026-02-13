# Data Model: Settings Configuration Management

**Date**: 2026-02-13
**Feature**: 002-settings-config

## Entities

### Config (Settings Model)

**Purpose**: Container for user configuration values that persist across sessions

**File**: `src/models/config.py`

**Fields**:

| Field | Type | Constraints | Default | Description |
|-------|------|-------------|---------|-------------|
| model | str | None | "kimi-k2.5:cloud" | Ollama model name to use for LLM calls |
| temperature | float | 0.0 ≤ value ≤ 2.0 | 0.7 | LLM sampling temperature (creativity control) |
| max_tokens | int | value > 0 | 1000 | Maximum tokens to generate per LLM response |
| save_directory | str | None | ".conversations" | Directory path for saving conversation files |

**Validation Rules**:
- `temperature`: Pydantic Field with `ge=0.0, le=2.0` (Greater-or-equal, Less-or-equal)
- `max_tokens`: Pydantic Field with `gt=0` (Greater-than)
- `model`: No validation (defer to Ollama - fail at LLM call if model doesn't exist)
- `save_directory`: No validation (defer to file operations - fail when saving if directory invalid)

**Pydantic Model Definition** (pseudo-code):
```python
from pydantic import BaseModel, Field

class Config(BaseModel):
    """User configuration settings."""
    model: str = "kimi-k2.5:cloud"
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1000, gt=0)
    save_directory: str = ".conversations"
```

**Serialization**:
- To TOML: `config.model_dump()` → `tomli_w.dumps()`
- From TOML: `tomli.loads()` → `Config(**toml_data)`

---

### ConfigService (Service Layer)

**Purpose**: Manage config file lifecycle (load, save, reset, display)

**File**: `src/services/config_service.py`

**Methods**:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `__init__` | config_path: Path = None | None | Initialize service with config file path (default: ~/.shoptalk/config.toml) |
| `load_config` | None | Config | Load config from file, create with defaults if missing |
| `save_config` | config: Config | None | Write config to file (overwrite) |
| `reset_config` | None | Config | Reset config file to defaults and return new Config |
| `merge_cli_args` | config: Config, cli_args: dict | Config | Merge non-None CLI args over config values |

**State**:
- `config_path: Path` - Path to config.toml file
- `config_dir: Path` - Path to ~/.shoptalk/ directory

**Logic Flow**:

**load_config()**:
1. Check if config_file exists
2. If not exists:
   - Create config_dir with `mkdir(parents=True, exist_ok=True)`
   - Create default Config instance
   - Write to file with `tomli_w.dumps(config.model_dump())`
3. If exists:
   - Read file bytes
   - Parse with `tomli.loads()`
   - Validate with `Config(**toml_data)`
4. Return Config instance

**save_config(config)**:
1. Ensure config_dir exists (should exist from load_config)
2. Serialize config: `tomli_w.dumps(config.model_dump())`
3. Write bytes to config_file
4. Fail fast on write errors (no error handling)

**reset_config()**:
1. Create default Config instance
2. Call `save_config(default_config)`
3. Return default_config

**merge_cli_args(config, cli_args)**:
1. Convert config to dict: `config_dict = config.model_dump()`
2. Filter cli_args to remove None values: `overrides = {k: v for k, v in cli_args.items() if v is not None}`
3. Merge: `merged = {**config_dict, **overrides}`
4. Validate: `Config(**merged)`
5. Return new Config instance

---

## Relationships

```text
Config (Pydantic Model)
  ↓ used by
ConfigService
  ↓ provides Config to
ChatInterface (__init__ receives Config)
  ↓ passes config values to
AgentService (model, temperature, max_tokens)
OllamaClient (model, temperature, max_tokens)
PersistenceService (save_directory)
```

**Integration Points**:
1. `__main__.py`: Create ConfigService, load config, merge CLI args, pass to ChatInterface
2. `ChatInterface.__init__`: Accept config parameter, store as instance variable
3. `ChatInterface.run()`: Check for "settings" command, display current config
4. `AgentService.__init__`: Accept model, temperature, max_tokens from config
5. `OllamaClient.__init__`: Accept model, temperature, max_tokens from config
6. `PersistenceService`: Use config.save_directory for conversation file paths

---

## State Transitions

**Config Lifecycle**:
```
[No config file]
  → First launch: Create ~/.shoptalk/config.toml with defaults
  → Config file exists

[Config file exists]
  → Load on each launch
  → Validate (fail fast on invalid)
  → Merge CLI overrides
  → Use during session

[During session]
  → User types "settings": Display current config
  → User types "reset settings": Write defaults to file (takes effect next launch)
  → User uses --reset-config: Write defaults and exit

[Config file corrupted]
  → Fail fast at startup with clear error message (file path + parse error)
```

**No runtime reloading**: Config is loaded once at startup. Changes to config.toml require restart.

---

## Example Config File

**~/.shoptalk/config.toml** (default):
```toml
model = "kimi-k2.5:cloud"
temperature = 0.7
max_tokens = 1000
save_directory = ".conversations"
```

**~/.shoptalk/config.toml** (custom):
```toml
model = "mistral"
temperature = 0.9
max_tokens = 2000
save_directory = "/Users/john/shoptalk-history"
```

---

## Validation Error Examples

**Invalid temperature** (config.toml):
```toml
temperature = 5.0  # Out of range
```
Error: `ValidationError: temperature must be between 0.0 and 2.0 (got 5.0)`

**Invalid max_tokens** (config.toml):
```toml
max_tokens = -100  # Negative
```
Error: `ValidationError: max_tokens must be greater than 0 (got -100)`

**Invalid TOML syntax** (config.toml):
```toml
model = "mistral
# Missing closing quote
```
Error: `TOMLDecodeError: Invalid TOML at line 1: Unterminated string`

---

## Notes

- No database, no relationships, no migrations (file-based config)
- Config is immutable during session (no live reloading)
- Unknown fields in TOML are ignored by Pydantic (forward compatibility)
- No encryption or obfuscation (plain text TOML)
- No config versioning or migration logic (manual updates if schema changes)
