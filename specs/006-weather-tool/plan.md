# Implementation Plan: Weather Tool

**Branch**: `006-weather-tool` | **Date**: 2026-02-13 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/006-weather-tool/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Add a weather tool that retrieves current weather conditions and forecasts for locations. Primary use case (P1 MVP) is current weather retrieval: "What's the weather?" → returns temperature (C/F), conditions, humidity, wind. Secondary use case (P2) is forecast retrieval (3-5 days). Integrates with geocoding tool (feature 005) for location resolution - supports both auto-detect current location and explicit location specification. Uses external weather API for real-time data. Returns structured dictionary with current conditions and optional forecast array. Designed for natural language weather queries.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Python standard library (urllib, json) only - uses external weather API via HTTP
**Storage**: N/A (stateless tool, no caching)
**Testing**: None (prototype - Constitution Principle I)
**Target Platform**: CLI (cross-platform: macOS, Linux, Windows)
**Project Type**: Single project
**Performance Goals**: <3 seconds for weather lookups (including API call latency)
**Constraints**: Must use free-tier API, must integrate with feature 005 geocoding tool, must return temperatures in both C and F
**Scale/Scope**: Single tool class, ~300-400 lines of code total (handles current weather + forecast)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Prototype Requirements** (per ShopTalk Constitution v1.0.0):
- [X] One class per file architecture confirmed (Principle II) - WeatherTool in `src/tools/weather_tool.py`
- [X] All function signatures will include type hints (Principle III) - All methods type-annotated
- [X] `uv` configured for dependency management (Principle IV) - Already configured in project
- [X] `ty` configured for type checking (Principle III) - Already configured in project
- [X] No test infrastructure required (Principle I - Prototype Velocity) - No tests needed
- [X] No error handling framework required (Principle V - Fail Fast) - Let API errors bubble up

**Notes**:
- Tests are NOT required for this prototype (Constitution Principle I)
- Error trapping is NOT required; code should fail fast if API calls fail (Constitution Principle V)
- Complexity justification NOT required for prototype features
- All Constitution gates PASS - ready for implementation
- **Research complete**: Using OpenWeatherMap for weather data, urllib for HTTP (no external dependencies), integrating with feature 005 GeocodingTool

## Project Structure

### Documentation (this feature)

```text
specs/006-weather-tool/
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
├── tools/               # Existing: Agent tools directory
│   ├── datetime_tool.py     # Existing: DateTimeTool class
│   ├── user_info_tool.py    # Existing: UserInfoTool class
│   ├── geocoding_tool.py    # Existing: GeocodingTool class (feature 005)
│   └── weather_tool.py      # NEW: WeatherTool class
└── __main__.py          # Existing: Entry point (register new tool)
```

**Structure Decision**: Using existing single-project structure under `src/`. Adding WeatherTool to existing `src/tools/` directory. Follows one-class-per-file principle with `WeatherTool` in `weather_tool.py`. Tool will handle both current weather (US1-P1) and forecast (US2-P2) in the same class with different methods or via optional parameter.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. All Constitution requirements satisfied.
