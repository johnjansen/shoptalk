# shoptalk Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-02-13

## Active Technologies
- Python 3.11+ + pydantic (existing), tomli (read TOML), tomli-w or tomlkit (write TOML), pathlib (stdlib) (002-settings-config)
- File-based TOML at `~/.shoptalk/config.toml` (002-settings-config)
- Python 3.11+ + Python standard library `datetime` module only (003-datetime-tool)
- N/A (stateless tool) (003-datetime-tool)
- Python 3.11+ + Python standard library (os, platform, getpass, socket, pathlib) only (004-user-info-tool)
- Python 3.11+ + Python standard library (urllib.request, urllib.error, json) only (005-user-location-tool)
- External APIs: Nominatim (OpenStreetMap) for geocoding, ip-api.com for IP geolocation (both free tier, no API keys) (005-user-location-tool)
- Python 3.11+ + Python standard library (urllib.request, urllib.error, json, os) only (006-weather-tool)
- External API: OpenWeatherMap One Call API 3.0 for weather data (free tier 1000 calls/day, requires API key in OPENWEATHER_API_KEY env var) (006-weather-tool)
- Integrates with GeocodingTool (feature 005) for location resolution (006-weather-tool)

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
- 006-weather-tool: Added Python 3.11+ + Python standard library (urllib.request, urllib.error, json, os) only; External API: OpenWeatherMap One Call API 3.0 for weather data (free tier 1000 calls/day, requires API key in OPENWEATHER_API_KEY env var); Integrates with GeocodingTool (feature 005) for location resolution
- 005-user-location-tool: Added Python 3.11+ + Python standard library (urllib.request, urllib.error, json) only; External APIs: Nominatim (OpenStreetMap) for geocoding, ip-api.com for IP geolocation (both free tier, no API keys)
- 004-user-info-tool: Added Python 3.11+ + Python standard library (os, platform, getpass, socket, pathlib) only
- 003-datetime-tool: Added Python 3.11+ + Python standard library `datetime` module only
- 002-settings-config: Added Python 3.11+ + pydantic (existing), tomli (read TOML), tomli-w or tomlkit (write TOML), pathlib (stdlib)


<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
