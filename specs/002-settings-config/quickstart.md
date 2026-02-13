# Quickstart: Settings Configuration Management

**Feature**: 002-settings-config
**Date**: 2026-02-13

## Overview

This feature adds persistent configuration to shoptalk via `~/.shoptalk/config.toml`. Users can set default values for model, temperature, max_tokens, and save_directory that persist across sessions. CLI arguments override config file values.

---

## Basic Usage

### First Launch (Automatic Initialization)

```bash
# First time running shoptalk
$ shoptalk

# Output:
ShopTalk - Multi-turn Agentic CLI Chat
Available commands: exit, quit, save, settings, help
Using model: kimi-k2.5:cloud

# ~/.shoptalk/config.toml is created automatically with defaults:
# model = "kimi-k2.5:cloud"
# temperature = 0.7
# max_tokens = 1000
# save_directory = ".conversations"
```

### View Current Settings (In-Chat Command)

```bash
You: settings

# Output:
Current Settings:
┌────────────────┬─────────────────┬─────────────┐
│ Setting        │ Value           │ Source      │
├────────────────┼─────────────────┼─────────────┤
│ model          │ kimi-k2.5:cloud │ config file │
│ temperature    │ 0.7             │ config file │
│ max_tokens     │ 1000            │ config file │
│ save_directory │ .conversations  │ config file │
└────────────────┴─────────────────┴─────────────┘
```

### View Settings (CLI Flag)

```bash
# Display settings and exit without starting chat
$ shoptalk --show-settings

# Output:
ShopTalk Configuration:
  model: kimi-k2.5:cloud (from config file)
  temperature: 0.7 (from config file)
  max_tokens: 1000 (from config file)
  save_directory: .conversations (from config file)
```

---

## Customizing Settings

### Edit Config File Manually

```bash
# Open config file in editor
$ vim ~/.shoptalk/config.toml

# Change settings:
model = "mistral"
temperature = 0.9
max_tokens = 2000
save_directory = "~/Documents/shoptalk-history"

# Save and exit

# Launch shoptalk - new settings are used
$ shoptalk

# Output:
ShopTalk - Multi-turn Agentic CLI Chat
Using model: mistral  # <-- Custom model from config
```

### Override with CLI Arguments (Temporary)

```bash
# Config file has model=llama2, but use mistral for this session
$ shoptalk --model mistral --temperature 0.9

# Output:
ShopTalk - Multi-turn Agentic CLI Chat
Using model: mistral  # <-- CLI override

You: settings

# Output:
Current Settings:
┌────────────────┬─────────────┬─────────────┐
│ Setting        │ Value       │ Source      │
├────────────────┼─────────────┼─────────────┤
│ model          │ mistral     │ CLI         │  # <-- CLI override
│ temperature    │ 0.9         │ CLI         │  # <-- CLI override
│ max_tokens     │ 1000        │ config file │  # <-- From config
│ save_directory │ .conversations │ config file │
└────────────────┴─────────────┴─────────────┘
```

### Reset to Defaults

**In-Chat Command**:
```bash
You: reset settings

# Output:
Settings reset to defaults. Changes will take effect on next launch.

# Note: Current session continues with existing settings
# On next launch, config.toml will have default values
```

**CLI Flag (Reset and Exit)**:
```bash
$ shoptalk --reset-config

# Output:
Configuration reset to defaults:
  model: kimi-k2.5:cloud
  temperature: 0.7
  max_tokens: 1000
  save_directory: .conversations

Config file updated: ~/.shoptalk/config.toml
```

---

## User Stories

### User Story 1: Persistent Defaults (P1 - MVP)

**Scenario**: User prefers mistral model and higher temperature

```bash
# Edit config
$ vim ~/.shoptalk/config.toml
# Set: model = "mistral", temperature = 0.9

# Launch without CLI args
$ shoptalk
# Uses mistral at 0.9 every time

# No need to type --model mistral --temperature 0.9 on every launch!
```

**Validation**: Model name in welcome message shows "mistral", temperature visible via "settings" command

---

### User Story 2: CLI Override Priority (P2)

**Scenario**: User's default is kimi-k2.5:cloud, but wants to try codellama for one session

```bash
# Config has model=kimi-k2.5:cloud
$ shoptalk --model codellama

# Uses codellama for this session only
# Next launch (without --model flag) will use kimi-k2.5:cloud again
```

**Validation**: Welcome message shows codellama, "settings" command shows "CLI" source

---

### User Story 3: Settings Inspection and Reset (P3)

**Scenario**: User forgets current config, wants to see active settings

```bash
# In chat
You: settings

# See all active settings with source (config file / CLI / default)
```

**Scenario**: User's config is messed up, wants to start fresh

```bash
$ shoptalk --reset-config
# Config file is overwritten with defaults
```

---

## Configuration Priority

**Priority Order**: CLI arguments > config file > hardcoded defaults

**Example**:
```toml
# ~/.shoptalk/config.toml
model = "mistral"
temperature = 0.9
```

```bash
# Launch with partial CLI override
$ shoptalk --model codellama

# Effective settings:
# model: codellama        (from CLI - overrides config)
# temperature: 0.9        (from config file)
# max_tokens: 1000        (from hardcoded defaults)
# save_directory: .conversations (from hardcoded defaults)
```

---

## Error Handling (Fail Fast)

### Invalid Temperature Range

```toml
# ~/.shoptalk/config.toml
temperature = 5.0  # Out of range
```

```bash
$ shoptalk

# Output:
Error loading configuration from ~/.shoptalk/config.toml:
  temperature must be between 0.0 and 2.0 (got 5.0)

# Fix: Edit config.toml and set temperature to valid range (0.0-2.0)
```

### Invalid TOML Syntax

```toml
# ~/.shoptalk/config.toml
model = "mistral
# Missing closing quote
```

```bash
$ shoptalk

# Output:
Error parsing configuration file ~/.shoptalk/config.toml:
  Invalid TOML syntax at line 1: Unterminated string

# Fix: Edit config.toml and fix syntax error
```

### Missing Model in Ollama

```toml
# ~/.shoptalk/config.toml
model = "nonexistent-model"
```

```bash
$ shoptalk

# Launches successfully (model validation deferred to Ollama)

You: Hello

# Output (at first LLM call):
Error: Ollama model "nonexistent-model" not found.
Hint: Run 'ollama pull nonexistent-model' or change model in ~/.shoptalk/config.toml

# Fix: Either pull the model with ollama or edit config to use existing model
```

---

## File Locations

| Item | Path | Description |
|------|------|-------------|
| Config file | `~/.shoptalk/config.toml` | User configuration (TOML format) |
| Config directory | `~/.shoptalk/` | Parent directory for config and future files |
| Conversations | (varies) | Controlled by `save_directory` setting in config |

**Default conversation directory**: `.conversations` (relative to current working directory)

**Custom conversation directory** (example):
```toml
# ~/.shoptalk/config.toml
save_directory = "~/Documents/shoptalk-chats"
```

---

## Integration with Existing Features

### Conversation Persistence (from 001-agentic-cli-chat)

```toml
# ~/.shoptalk/config.toml
save_directory = "~/Documents/shoptalk-chats"
```

```bash
# Conversations are saved to custom directory
You: save
Info: Conversation saved to ~/Documents/shoptalk-chats/<uuid>.json

# Load from custom directory
$ shoptalk --load ~/Documents/shoptalk-chats/<uuid>.json
```

### Agent Tool Execution (from 001-agentic-cli-chat)

Settings do not affect tool execution (read_file, write_file). Tools continue to work as before.

---

## Notes

- Config file is read once at startup (no live reloading during session)
- Changes to config.toml require restarting shoptalk to take effect
- CLI overrides are temporary (not saved to config file)
- "reset settings" in-chat command writes to config file but doesn't affect current session
- Unknown fields in config.toml are ignored (forward compatibility)
- No encryption or obfuscation (config file is plain text)

---

## Common Workflows

### Workflow 1: Set and Forget

1. Edit `~/.shoptalk/config.toml` with preferred settings
2. Launch `shoptalk` (no CLI args needed)
3. Settings persist across all future sessions

### Workflow 2: Experiment with Temporary Override

1. Launch `shoptalk --model codellama --temperature 1.0`
2. Try new settings for this session
3. Next launch uses config file defaults (no persistent change)

### Workflow 3: Reset After Messing Up Config

1. Config file has errors or undesired settings
2. Run `shoptalk --reset-config`
3. Config file is restored to defaults
4. Edit config file again if needed

### Workflow 4: Check What Settings Are Active

1. Launch `shoptalk`
2. Type `settings` in chat
3. See all active settings with source indicators (config / CLI / default)
