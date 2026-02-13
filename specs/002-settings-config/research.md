# Research: Settings Configuration Management

**Date**: 2026-02-13
**Feature**: Settings Configuration Management (002-settings-config)

## Research Questions

### 1. TOML Library Selection for Python

**Question**: Which TOML library should we use for reading and writing config files?

**Options Evaluated**:

1. **tomli (read) + tomli-w (write)** ✅ SELECTED
   - tomli: Fast, lightweight TOML parser (read-only)
   - tomli-w: Companion library for writing TOML
   - Both are minimal, focused, and well-maintained
   - tomli is stdlib-compatible (similar to tomllib in Python 3.11+)
   - Separate read/write = smaller footprint if only reading needed

2. **tomlkit**
   - Full-featured TOML library with style preservation
   - Can parse and write TOML while maintaining comments, formatting
   - Heavier dependency than tomli+tomli-w
   - Overkill for simple config use case (we don't need comment preservation)

3. **toml (deprecated)**
   - Original Python TOML library
   - No longer maintained, should not be used

**Decision**: Use **tomli for reading** and **tomli-w for writing**

**Rationale**:
- Lightweight and focused on our use case (parse config, write defaults)
- tomli is fast and spec-compliant (TOML 1.0.0)
- No need for comment preservation or style-aware writing
- Smaller dependency footprint than tomlkit
- Python 3.11+ includes tomllib (stdlib version of tomli) - we can migrate later if needed

**Implementation Notes**:
- For reading: `import tomli; config = tomli.loads(file.read_text())`
- For writing: `import tomli_w; file.write_bytes(tomli_w.dumps(config))`
- Binary mode required for tomli (uses bytes), text mode for tomli-w output
- Pydantic integration: Use `model.model_dump()` → `tomli_w.dumps()` for serialization
- Error handling: `tomli.TOMLDecodeError` for parse errors (let it fail fast)

---

### 2. Config Priority and Merge Strategy

**Question**: How should we merge default values, config file values, and CLI arguments?

**Decision**: Three-layer priority system (CLI > config file > defaults)

**Implementation Strategy**:
1. Load hardcoded defaults into Settings model
2. If config.toml exists: Load and merge into Settings (overwrite defaults)
3. After argparse: Merge CLI args into Settings (overwrite config/defaults)

**Pseudo-logic**:
```
defaults = Settings(model="llama2", temperature=0.7, ...)
if config_file_exists:
    file_data = load_toml()
    config = Settings(**{**defaults.model_dump(), **file_data})
else:
    config = defaults

# After argparse:
cli_overrides = {k: v for k, v in args if v is not None}
final_config = Settings(**{**config.model_dump(), **cli_overrides})
```

**Rationale**:
- Clear priority order is intuitive for users
- Pydantic validation runs on merged result (catch invalid values early)
- None-checking for CLI args prevents empty flags from overriding config

---

### 3. Config File Location and Initialization

**Question**: Where should config file live and when should it be created?

**Decision**: `~/.shoptalk/config.toml`, create on first launch

**Path Resolution**:
- Use `pathlib.Path.home()` for ~ expansion (cross-platform)
- Config file: `Path.home() / ".shoptalk" / "config.toml"`
- Config directory: `Path.home() / ".shoptalk"`

**Initialization Logic**:
```python
config_dir = Path.home() / ".shoptalk"
config_file = config_dir / "config.toml"

if not config_file.exists():
    config_dir.mkdir(parents=True, exist_ok=True)
    default_config = Settings()  # Use Pydantic defaults
    config_file.write_bytes(tomli_w.dumps(default_config.model_dump()))
```

**Rationale**:
- ~/.shoptalk/ is standard for user-level config on Unix-like systems
- Works on Windows (Path.home() resolves correctly)
- Auto-creation provides good UX (no manual setup required)
- Fail-fast on permission errors (no silent fallback to defaults)

---

### 4. Settings Validation Rules

**Question**: What validation should we apply to config values?

**Decision**: Use Pydantic Field validators for range/type checking

**Validation Rules**:
- `model: str` - No validation (any string accepted, Ollama will fail if model doesn't exist)
- `temperature: float` - Range: 0.0 to 2.0 (Pydantic Field with ge=0.0, le=2.0)
- `max_tokens: int` - Positive integer (Pydantic Field with gt=0)
- `save_directory: str` - Any string (no validation, fail at runtime if directory invalid)

**Rationale**:
- Pydantic validation provides clear error messages
- Fail-fast on invalid config at startup (before any agent calls)
- Model validation deferred to Ollama (avoids hard-coding model list)
- Path validation deferred to file operations (simpler, fail-fast principle)

---

## Dependencies Added

Update `pyproject.toml`:
```toml
dependencies = [
    "pydantic>=2.0",
    "pydantic-ai",
    "ollama",
    "rich>=13.0",
    "tomli>=2.0.0",      # NEW: TOML parsing (read)
    "tomli-w>=1.0.0",    # NEW: TOML writing
]
```

**Note**: Python 3.11+ includes `tomllib` in stdlib, but it's read-only. We need tomli-w for writing regardless.

---

## Best Practices

### Config Loading Pattern
1. Check if config file exists
2. If not: Create directory + file with defaults, then load
3. If yes: Load and validate with Pydantic
4. On validation error: Fail fast with clear message (file path + error)

### CLI Integration Pattern
1. Parse CLI args with argparse (defaults=None for all optional args)
2. Filter out None values from argparse result
3. Merge non-None CLI values over config values
4. Pass final Settings object to ChatInterface

### Settings Display Pattern
Use rich Table to display settings with source indicators:
```
| Setting        | Value     | Source      |
|----------------|-----------|-------------|
| model          | mistral   | CLI         |
| temperature    | 0.7       | config file |
| max_tokens     | 1000      | default     |
| save_directory | .convos   | config file |
```

---

## Technical Decisions Summary

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Read library | tomli | Lightweight, fast, stdlib-compatible |
| Write library | tomli-w | Companion to tomli, minimal footprint |
| Config location | ~/.shoptalk/config.toml | Standard user config location |
| Priority order | CLI > config > defaults | Intuitive for users |
| Validation | Pydantic Field validators | Clear errors, type safety |
| Initialization | Auto-create on first launch | Good UX, no manual setup |
| Error handling | Fail fast with clear messages | Prototype principle |
