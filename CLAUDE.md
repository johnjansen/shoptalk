# shoptalk Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-02-13

## Active Technologies
- Python 3.11+ + pydantic (existing), tomli (read TOML), tomli-w or tomlkit (write TOML), pathlib (stdlib) (002-settings-config)
- File-based TOML at `~/.shoptalk/config.toml` (002-settings-config)

- Python 3.11+ + pydantic-ai (agent framework), ollama-python (LLM client), pydantic (data validation), rich (terminal formatting) (001-agentic-cli-chat)

## Project Structure

```text
src/
tests/
```

## Commands

cd src [ONLY COMMANDS FOR ACTIVE TECHNOLOGIES][ONLY COMMANDS FOR ACTIVE TECHNOLOGIES] pytest [ONLY COMMANDS FOR ACTIVE TECHNOLOGIES][ONLY COMMANDS FOR ACTIVE TECHNOLOGIES] ruff check .

## Code Style

Python 3.11+: Follow standard conventions

## Recent Changes
- 002-settings-config: Added Python 3.11+ + pydantic (existing), tomli (read TOML), tomli-w or tomlkit (write TOML), pathlib (stdlib)

- 001-agentic-cli-chat: Added Python 3.11+ + pydantic-ai (agent framework), ollama-python (LLM client), pydantic (data validation), rich (terminal formatting)

<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
