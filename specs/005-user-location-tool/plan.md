# Implementation Plan: Geocoding Tool

**Branch**: `005-user-location-tool` | **Date**: 2026-02-13 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/005-user-location-tool/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Add a geocoding tool that converts location names (cities, places, addresses) to geographic coordinates and vice versa. Primary use case (P1 MVP) is forward geocoding: "Where is Paris?" → returns coordinates, timezone, country. Secondary use case (P2) is current location detection via IP geolocation. Uses external APIs for both geocoding and IP geolocation. Returns structured dictionary with coordinates, timezone, country, city, region. Designed to be used by other tools (like weather tool) that need coordinates.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Python standard library (urllib, json) only - uses Nominatim API for geocoding and ip-api.com for IP geolocation
**Storage**: N/A (stateless tool, no caching)
**Testing**: None (prototype - Constitution Principle I)
**Target Platform**: CLI (cross-platform: macOS, Linux, Windows)
**Project Type**: Single project
**Performance Goals**: <2 seconds for geocoding lookups (including API call latency)
**Constraints**: Must use free-tier APIs, must return structured data (dict/JSON), city-level accuracy sufficient
**Scale/Scope**: Single tool class, ~200-300 lines of code total (handles two APIs: geocoding + IP geolocation)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Prototype Requirements** (per ShopTalk Constitution v1.0.0):
- [X] One class per file architecture confirmed (Principle II) - GeocodingTool in `src/tools/geocoding_tool.py`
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
- **Research complete**: Using Nominatim (OpenStreetMap) for geocoding, ip-api.com for IP geolocation, urllib for HTTP (no external dependencies)

## Project Structure

### Documentation (this feature)

```text
specs/005-user-location-tool/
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
│   └── geocoding_tool.py    # NEW: GeocodingTool class
└── __main__.py          # Existing: Entry point (register new tool)
```

**Structure Decision**: Using existing single-project structure under `src/`. Adding GeocodingTool to existing `src/tools/` directory. Follows one-class-per-file principle with `GeocodingTool` in `geocoding_tool.py`. Tool will handle both forward geocoding (US1-P1) and current location detection (US2-P2) in the same class with different methods or via optional parameter.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. All Constitution requirements satisfied.
