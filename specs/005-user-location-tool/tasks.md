# Tasks: Geocoding Tool

**Input**: Design documents from `/specs/005-user-location-tool/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Tests**: This is a PROTOTYPE project (Constitution Principle I: Prototype Velocity). NO tests are required or expected. Validation happens through manual experimentation and fail-fast behavior during development.

**Organization**: Tasks are grouped by user story to enable independent implementation and validation of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1)
- Include exact file paths in descriptions

## Path Conventions

- Single project structure: `src/` at repository root
- Existing tools directory: `src/tools/` (created in feature 003)

---

## Phase 1: Setup (Infrastructure)

**Purpose**: Verify tools directory exists (should already exist from features 003, 004)

- [X] T001 Verify src/tools/ directory exists (created in feature 003-datetime-tool)

**Checkpoint**: Tools directory structure ready (likely already complete from previous features)

---

## Phase 2: User Story 1 - Location Geocoding (Priority: P1) 🎯 MVP

**Goal**: Enable agent to convert location names (cities, places, addresses, zip codes) to geographic coordinates and information using forward geocoding

**Independent Validation**: Ask agent "Where is Paris?" and verify response includes coordinates (48.86°N, 2.32°E), country (France), region (Île-de-France), and other geographic data from Nominatim API

### Implementation for User Story 1

- [X] T002 [US1] Create GeocodingTool class skeleton in src/tools/geocoding_tool.py with execute(location: Optional[str] = None) method signature
- [X] T003 [US1] Implement _fetch_json(url: str) helper method in src/tools/geocoding_tool.py using urllib.request with User-Agent header
- [X] T004 [US1] Implement _geocode_location(location: str) method in src/tools/geocoding_tool.py to construct Nominatim API URL and call _fetch_json
- [X] T005 [US1] Implement _parse_nominatim_response(data: list) method in src/tools/geocoding_tool.py to extract and normalize API response
- [X] T006 [US1] Implement execute() method in src/tools/geocoding_tool.py for forward geocoding (when location parameter provided)
- [X] T007 [US1] Add type hints to GeocodingTool class (execute() returns dict[str, Any], all helper methods typed)
- [X] T008 [US1] Update src/tools/__init__.py to export GeocodingTool
- [X] T009 [US1] Register GeocodingTool with agent service in src/services/agent_service.py or src/__main__.py
- [X] T010 [US1] Update agent to recognize geocoding queries ("Where is X?", "What are coordinates for X?", "What timezone is X in?")

**Checkpoint**: GeocodingTool functional for forward geocoding. User can ask "Where is Tokyo?" and get coordinates, country, timezone from Nominatim API.

---

## Phase 3: User Story 2 - Current Location Detection (Priority: P2)

**Goal**: Enable agent to automatically detect user's current geographic location via IP geolocation when no location is specified

**Independent Validation**: Ask agent "Where am I?" and verify response includes current city, country, timezone based on IP address via ip-api.com

### Implementation for User Story 2

- [X] T011 [US2] Implement _get_current_location() method in src/tools/geocoding_tool.py to call ip-api.com API
- [X] T012 [US2] Implement _parse_ip_api_response(data: dict) method in src/tools/geocoding_tool.py to extract and normalize API response
- [X] T013 [US2] Update execute() method in src/tools/geocoding_tool.py to handle None parameter (current location detection)
- [X] T014 [US2] Update agent to recognize current location queries ("Where am I?", "What's my current location?", "What's my timezone?")

**Checkpoint**: GeocodingTool functional for both forward geocoding (US1) and current location detection (US2). User can ask both "Where is Paris?" and "Where am I?".

---

## Phase 4: Polish & Validation

**Purpose**: Final validation and documentation

- [ ] T015 Manual validation: Ask agent "Where is Paris?" and verify coordinates (48.86°N, 2.32°E), country (France), region match Nominatim data
- [ ] T016 Manual validation: Ask agent "Where is Tokyo?" and verify coordinates (35.68°N, 139.76°E), country (Japan) match Nominatim data
- [ ] T017 Manual validation: Ask agent "Where is New York?" and verify coordinates (40.71°N, 74.01°W), country (United States) match Nominatim data
- [ ] T018 Manual validation: Ask agent "Where is 10001?" (zip code) and verify location returned for New York zip code
- [ ] T019 Manual validation: Ask agent "Where am I?" and verify current city, country, timezone match actual location via ip-api.com
- [ ] T020 Manual validation: Ask agent "What's my current timezone?" and verify timezone identifier (e.g., "America/Los_Angeles") is correct
- [ ] T021 Manual validation: Verify forward geocoding execution time (<2 seconds including API latency) using Python time.perf_counter()
- [ ] T022 Manual validation: Verify current location detection execution time (<1 second including API latency) using Python time.perf_counter()
- [ ] T023 Manual validation: Compare results with external services (Google Maps, OpenStreetMap) to verify coordinate accuracy
- [ ] T024 Manual validation: Test edge case - ambiguous location (e.g., "Springfield") and verify most prominent match returned
- [ ] T025 Manual validation: Test edge case - invalid location (e.g., "Zzzzz") and verify fail-fast behavior (no silent errors)
- [X] T026 Run ty type checker to verify all type hints are correct
- [X] T027 Verify GeocodingTool follows one-class-per-file principle (Constitution Principle II)
- [X] T028 Verify no error handling present (fail fast - Constitution Principle V)
- [X] T029 Verify User-Agent header set for Nominatim API compliance (per research.md best practices)
- [X] T030 Test integration potential: Verify GeocodingTool output format is consumable by other tools (e.g., weather tool can use coordinates)

**Checkpoint**: All success criteria validated (SC-001 through SC-006)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - verify existing infrastructure
- **User Story 1 (Phase 2)**: Depends on Setup completion (needs src/tools/ directory)
- **User Story 2 (Phase 3)**: Depends on User Story 1 completion (extends execute() method, reuses _fetch_json helper)
- **Polish (Phase 4)**: Depends on both User Stories 1 and 2 completion

### Within User Story 1

Sequential execution order:
1. T002: Create GeocodingTool class skeleton
2. T003: Implement _fetch_json helper (required by T004)
3. T004: Implement _geocode_location method (requires T003)
4. T005: Implement _parse_nominatim_response method
5. T006: Implement execute() for forward geocoding (requires T004, T005)
6. T007: Add type hints (parallel with T002-T006)
7. T008: Update __init__.py (requires T002)
8. T009-T010: Integrate with agent (requires T002-T008 complete)

### Within User Story 2

Sequential execution order:
1. T011: Implement _get_current_location method (reuses _fetch_json from T003)
2. T012: Implement _parse_ip_api_response method
3. T013: Update execute() to handle None parameter (requires T011, T012)
4. T014: Update agent for current location queries (requires T013)

### Parallel Opportunities

- T007 (type hints) can be done in parallel with T002-T006 (implementation)
- T015-T025 (manual validation tasks) can be done in parallel once implementation complete
- T026-T030 (verification tasks) can be done in parallel

---

## Parallel Example: User Story 1 Core Implementation

```bash
# Sequential dependencies (must be in order):
Task T002: "Create GeocodingTool class skeleton"
Task T003: "Implement _fetch_json helper method"
Task T004: "Implement _geocode_location method" (depends on T003)
Task T005: "Implement _parse_nominatim_response method"
Task T006: "Implement execute() for forward geocoding" (depends on T004, T005)

# Then integration tasks:
Task T009: "Register GeocodingTool with agent service"
Task T010: "Update agent query recognition for geocoding queries"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001)
2. Complete Phase 2: User Story 1 (T002-T010)
3. **STOP and VALIDATE**: Test forward geocoding independently (T015-T018, T021, T023-T024)
4. Deploy/demo if ready (basic geocoding works)

### Incremental Delivery

1. **Setup** → Verify tools infrastructure (likely already exists)
2. **Implement User Story 1** → Forward geocoding ("Where is Paris?") → Test independently
3. **CHECKPOINT**: MVP functional - agent can look up any location by name
4. **Implement User Story 2** → Current location detection ("Where am I?") → Test independently
5. **CHECKPOINT**: Full feature functional - both forward geocoding and current location
6. **Validate** → Comprehensive testing of both user stories
7. **Done** → Feature complete

### User Story Dependencies

- **User Story 1 (P1)**: No dependencies on other stories, can implement first
- **User Story 2 (P2)**: Depends on User Story 1 (_fetch_json helper, execute() method structure)
- This feature is a dependency for future tools (e.g., weather tool feature 006)

---

## Detailed Task Descriptions

### T001: Verify src/tools/ directory exists

```bash
ls -la src/tools/
# Should show: datetime_tool.py, user_info_tool.py, __init__.py (from features 003, 004)
```

**Why**: Ensures tools directory created in previous features is present
**Validates**: Directory exists at src/tools/

---

### T002: Create GeocodingTool class skeleton

```python
# src/tools/geocoding_tool.py
"""Geocoding tool for converting location names to coordinates."""

import json
import urllib.request
from typing import Any, Optional
from urllib.error import HTTPError, URLError


class GeocodingTool:
    """Tool that provides geographic coordinate information for locations."""

    def execute(self, location: Optional[str] = None) -> dict[str, Any]:
        """Returns geographic information for a location or current location.

        Args:
            location: Optional location string (city, place, address, zip code).
                     If None, detects current location via IP geolocation.

        Returns:
            dict[str, Any]: Dictionary with keys:
                latitude, longitude, city, country, country_code,
                region, timezone, formatted_address
        """
        # TODO: Implement
        pass
```

**Why**: Establishes class structure following one-class-per-file principle
**Validates**: File exists, class defined, method signature present with type hints

---

### T003: Implement _fetch_json helper method

```python
def _fetch_json(self, url: str) -> Any:
    """Fetch JSON from URL using urllib.

    Args:
        url: The URL to fetch JSON from

    Returns:
        Parsed JSON response (dict or list)
    """
    request = urllib.request.Request(
        url,
        headers={'User-Agent': 'ShopTalk/1.0'}
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode('utf-8'))
```

**Why**: Centralized HTTP request handling with proper User-Agent header (Nominatim requirement)
**Validates**: Can fetch JSON from URL, returns parsed data, times out appropriately

---

### T004: Implement _geocode_location method

```python
def _geocode_location(self, location: str) -> dict[str, Any]:
    """Geocode a location name to coordinates using Nominatim API.

    Args:
        location: Location string (city, place, address, zip code)

    Returns:
        Parsed response from Nominatim API
    """
    # URL encode location parameter
    from urllib.parse import quote
    encoded_location = quote(location)

    # Construct Nominatim API URL
    url = f"https://nominatim.openstreetmap.org/search?q={encoded_location}&format=json&limit=1"

    # Fetch and parse response
    data = self._fetch_json(url)
    return self._parse_nominatim_response(data)
```

**Why**: Handles forward geocoding API call to Nominatim
**Validates**: Constructs correct URL, calls API, returns parsed data

---

### T005: Implement _parse_nominatim_response method

```python
def _parse_nominatim_response(self, data: list) -> dict[str, Any]:
    """Parse Nominatim API response to standard format.

    Args:
        data: List of results from Nominatim API (may be empty)

    Returns:
        Standardized dictionary with geographic information
    """
    if not data:
        raise ValueError("Location not found")

    result = data[0]  # Take first (most prominent) match

    # Extract address components
    address = result.get('address', {})

    return {
        'latitude': float(result['lat']),
        'longitude': float(result['lon']),
        'city': address.get('city') or address.get('town') or address.get('village'),
        'region': address.get('state') or address.get('region'),
        'country': address.get('country'),
        'country_code': address.get('country_code', '').lower(),
        'timezone': None,  # Nominatim doesn't provide timezone
        'formatted_address': result.get('display_name')
    }
```

**Why**: Normalizes Nominatim response to standard dict structure
**Validates**: Returns dict with 8 keys, handles missing optional fields

---

### T006: Implement execute() for forward geocoding

```python
def execute(self, location: Optional[str] = None) -> dict[str, Any]:
    """Returns geographic information for a location or current location."""
    if location is None:
        # Current location detection (User Story 2)
        return self._get_current_location()
    else:
        # Forward geocoding (User Story 1)
        return self._geocode_location(location)
```

**Why**: Main entry point for tool, routes to appropriate method
**Validates**: Calls correct method based on location parameter

---

### T007: Add type hints

Ensure all methods have complete type annotations:
- `execute(self, location: Optional[str] = None) -> dict[str, Any]`
- `_fetch_json(self, url: str) -> Any`
- `_geocode_location(self, location: str) -> dict[str, Any]`
- `_parse_nominatim_response(self, data: list) -> dict[str, Any]`
- Import statements for types: `from typing import Any, Optional`

**Why**: Constitution Principle III (Type Safety via ty)
**Validates**: `ty` passes with zero errors

---

### T008: Update __init__.py

```python
# src/tools/__init__.py
"""Agent tools for ShopTalk."""

from src.tools.datetime_tool import DateTimeTool
from src.tools.user_info_tool import UserInfoTool
from src.tools.geocoding_tool import GeocodingTool

__all__ = ["DateTimeTool", "UserInfoTool", "GeocodingTool"]
```

**Why**: Makes GeocodingTool importable from tools package
**Validates**: Can import from src.tools

---

### T009-T010: Register with agent service

Update agent service to include GeocodingTool in available tools and recognize geocoding queries.

**Why**: Makes tool accessible to agent for execution
**Validates**: Agent can call geocoding tool when prompted with location queries

---

### T011: Implement _get_current_location method

```python
def _get_current_location(self) -> dict[str, Any]:
    """Get current location via IP geolocation using ip-api.com.

    Returns:
        Parsed response from ip-api.com API
    """
    url = "http://ip-api.com/json/"
    data = self._fetch_json(url)
    return self._parse_ip_api_response(data)
```

**Why**: Handles current location detection via IP geolocation
**Validates**: Calls ip-api.com, returns parsed data

---

### T012: Implement _parse_ip_api_response method

```python
def _parse_ip_api_response(self, data: dict) -> dict[str, Any]:
    """Parse ip-api.com response to standard format.

    Args:
        data: Dictionary response from ip-api.com

    Returns:
        Standardized dictionary with geographic information
    """
    if data.get('status') != 'success':
        raise ValueError(f"IP geolocation failed: {data.get('message', 'Unknown error')}")

    return {
        'latitude': data['lat'],
        'longitude': data['lon'],
        'city': data.get('city'),
        'region': data.get('regionName'),
        'country': data.get('country'),
        'country_code': data.get('countryCode', '').lower(),
        'timezone': data.get('timezone'),
        'formatted_address': f"{data.get('city')}, {data.get('regionName')}, {data.get('country')}"
    }
```

**Why**: Normalizes ip-api.com response to standard dict structure
**Validates**: Returns dict with 8 keys, includes timezone (unlike Nominatim)

---

### T013: Update execute() to handle None parameter

Already implemented in T006 - verify it correctly routes to _get_current_location() when location is None.

**Why**: Enables current location detection (User Story 2)
**Validates**: execute() with no parameter calls IP geolocation, execute("Paris") calls forward geocoding

---

### T014: Update agent for current location queries

Update agent to recognize current location queries like "Where am I?", "What's my current location?", "What's my timezone?" and call geocoding tool with no parameter.

**Why**: Makes current location detection accessible via natural language
**Validates**: Agent calls geocoding tool without parameter when appropriate

---

### T015-T025: Manual validation

Test each acceptance scenario from spec.md:
1. Forward geocoding: "Where is Paris?" → verify coordinates, country, region
2. Forward geocoding: "Where is Tokyo?" → verify coordinates, country
3. Forward geocoding: "Where is New York?" → verify coordinates, country
4. Zip code lookup: "Where is 10001?" → verify New York location
5. Current location: "Where am I?" → verify city, country, timezone
6. Current location: "What's my current timezone?" → verify timezone
7. Performance: Verify forward geocoding <2 seconds
8. Performance: Verify current location <1 second
9. Accuracy: Compare with Google Maps/OpenStreetMap
10. Edge case: Ambiguous location (Springfield) → verify most prominent match
11. Edge case: Invalid location (Zzzzz) → verify fail-fast behavior

**Why**: Validates all success criteria (SC-001 through SC-006)
**Validates**: Feature meets all requirements

---

### T026-T030: Type checking and structure verification

Run `ty` and verify Constitution compliance:
- One class per file ✓
- Type hints on all methods ✓
- No error handling (fail fast) ✓
- User-Agent header set ✓
- Output format consumable by other tools ✓

**Why**: Constitution compliance before completion
**Validates**: All gates pass

---

## Notes

- Total tasks: 30 (10 setup/implementation for US1, 4 implementation for US2, 16 validation/polish)
- Estimated time: 3-4 hours for experienced developer
- External dependencies: Nominatim API, ip-api.com (both free tier, no API keys)
- Python stdlib only: urllib, json (no requests library)
- No tests required (prototype - Constitution Principle I)
- No error handling required (fail fast - Constitution Principle V)
- User Story 2 extends User Story 1 (reuses _fetch_json helper)
- MVP = User Story 1 only (forward geocoding)
- Full feature = Both User Stories 1 and 2
- This tool designed to be used by other tools (weather tool feature 006)

## Task Summary by Phase

- **Phase 1 (Setup)**: 1 task
- **Phase 2 (User Story 1 - Location Geocoding)**: 9 tasks
- **Phase 3 (User Story 2 - Current Location Detection)**: 4 tasks
- **Phase 4 (Polish)**: 16 tasks
- **Total**: 30 tasks

## Parallel Opportunities

- Phase 1: T001 standalone verification
- Phase 2: T007 (type hints) can be parallel with T002-T006 (implementation)
- Phase 4: T015-T025 all parallel (11 validation tasks), T026-T030 parallel (5 verification tasks)

**Maximum parallelization**: 11 concurrent tasks (during Phase 4 manual validation)
