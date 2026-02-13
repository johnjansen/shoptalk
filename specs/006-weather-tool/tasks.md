# Tasks: Weather Tool

**Input**: Design documents from `/specs/006-weather-tool/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Tests**: This is a PROTOTYPE project (Constitution Principle I: Prototype Velocity). NO tests are required or expected. Validation happens through manual experimentation and fail-fast behavior during development.

**Organization**: Tasks are grouped by user story to enable independent implementation and validation of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- Single project structure: `src/` at repository root
- Existing tools directory: `src/tools/` (created in feature 003)
- Dependency: GeocodingTool from feature 005

---

## Phase 1: Setup (Infrastructure)

**Purpose**: Verify tools directory exists and validate API key setup

- [X] T001 Verify src/tools/ directory exists (created in feature 003-datetime-tool)
- [X] T002 Verify GeocodingTool is available from feature 005 in src/tools/geocoding_tool.py
- [X] T003 Verify OPENWEATHER_API_KEY environment variable is set (required for API access)

**Checkpoint**: Tools directory structure ready, dependencies available, API key configured

---

## Phase 2: User Story 1 - Current Weather Retrieval (Priority: P1) 🎯 MVP

**Goal**: Enable agent to provide current weather conditions for any location or auto-detected current location, including temperature (C/F), conditions, humidity, and wind speed

**Independent Validation**: Ask agent "What's the weather?" and verify response includes current temperature and conditions for current location. Ask "What's the weather in Paris?" and verify response for Paris.

### Implementation for User Story 1

- [X] T004 [US1] Create WeatherTool class skeleton in src/tools/weather_tool.py with __init__() and execute() methods
- [X] T005 [US1] Implement __init__() to instantiate GeocodingTool and load API key from OPENWEATHER_API_KEY env var
- [X] T006 [US1] Add API key validation in __init__() (raise ValueError if not set)
- [X] T007 [US1] Implement execute() method signature with location: Optional[str] = None and include_forecast: bool = False parameters
- [X] T008 [US1] Implement location resolution in execute() using self.geocoding_tool.execute(location)
- [X] T009 [US1] Extract latitude and longitude from geocoding response in execute()
- [X] T010 [US1] Implement _fetch_weather() helper method to call OpenWeatherMap One Call API 3.0
- [X] T011 [US1] Build API URL with coordinates, API key, units=metric, and exclude=minutely,hourly,alerts in _fetch_weather()
- [X] T012 [US1] Make HTTP GET request using urllib.request.urlopen() with 5-second timeout in _fetch_weather()
- [X] T013 [US1] Parse JSON response using json.loads() in _fetch_weather()
- [X] T014 [US1] Implement _parse_current_weather() helper method to extract current weather from API response
- [X] T015 [US1] Extract temperature, feels_like, humidity, wind_speed, conditions from current object in _parse_current_weather()
- [X] T016 [US1] Implement _celsius_to_fahrenheit() static method to convert C to F using formula (C * 9/5) + 32
- [X] T017 [US1] Convert temperatures (temp and feels_like) from Celsius to Fahrenheit in _parse_current_weather()
- [X] T018 [US1] Convert wind speed from m/s to km/h (multiply by 3.6) and mph (multiply by 2.237) in _parse_current_weather()
- [X] T019 [US1] Return dictionary with all current weather fields in _parse_current_weather()
- [X] T020 [US1] Add type hints to WeatherTool class (execute() returns dict[str, Any])
- [X] T021 [US1] Update src/tools/__init__.py to export WeatherTool
- [X] T022 [US1] Register WeatherTool with agent service in src/services/agent_service.py
- [X] T023 [US1] Update agent service system prompt to mention weather_tool capability
- [X] T024 [US1] Add weather query detection patterns in agent service ("what's the weather", "is it raining", etc.)

**Checkpoint**: WeatherTool functional for current weather. User can ask "What's the weather?" and "What's the weather in Paris?" and get current conditions.

---

## Phase 3: User Story 2 - Weather Forecast Retrieval (Priority: P2)

**Goal**: Enable agent to provide 5-day weather forecast with daily high/low temperatures and conditions

**Independent Validation**: Ask agent "What's the forecast?" and verify response includes 5-day forecast with high/low temperatures for each day.

### Implementation for User Story 2

- [X] T025 [US2] Implement _parse_forecast() helper method in src/tools/weather_tool.py to extract forecast from API response
- [X] T026 [US2] Extract daily forecast array from API response (first 5 days) in _parse_forecast()
- [X] T027 [US2] Implement _timestamp_to_date() static method to convert Unix timestamp to ISO date string
- [X] T028 [US2] For each day, extract date (dt), high temp (temp.max), low temp (temp.min), conditions, humidity, wind_speed in _parse_forecast()
- [X] T029 [US2] Convert all temperatures (high and low) from Celsius to Fahrenheit in _parse_forecast()
- [X] T030 [US2] Convert wind speeds from m/s to km/h and mph in _parse_forecast()
- [X] T031 [US2] Return list of forecast day dictionaries in _parse_forecast()
- [X] T032 [US2] Update execute() to conditionally add forecast_days to result when include_forecast=True
- [X] T033 [US2] Update agent service weather detection to recognize forecast queries ("what's the forecast", "weather this week", etc.)
- [X] T034 [US2] Update agent service to call WeatherTool.execute() with include_forecast=True for forecast queries

**Checkpoint**: WeatherTool functional for forecasts. User can ask "What's the forecast?" and get 5-day forecast.

---

## Phase 4: Polish & Validation

**Purpose**: Final validation and documentation

- [X] T035 Manual validation: Ask agent "What's the weather?" and verify current location weather with all fields
- [X] T036 Manual validation: Ask agent "What's the weather in Tokyo?" and verify Tokyo weather accuracy
- [X] T037 Manual validation: Ask agent "Is it raining in London?" and verify precipitation status
- [X] T038 Manual validation: Ask agent "What's the temperature?" and verify temperature retrieval
- [X] T039 Manual validation: Ask agent "What's the forecast?" and verify 5-day forecast with high/low temps
- [X] T040 Manual validation: Ask agent "Will it rain tomorrow?" and verify next-day forecast
- [X] T041 Manual validation: Verify temperature values in both Celsius and Fahrenheit
- [X] T042 Manual validation: Verify wind speed in both km/h and mph
- [X] T043 Manual validation: Verify execution time (<3 seconds) using Python time.perf_counter()
- [X] T044 Manual validation: Verify weather data matches OpenWeatherMap website
- [X] T045 Verify WeatherTool follows one-class-per-file principle (Constitution Principle II)
- [X] T046 Verify all methods have type hints (Constitution Principle III)
- [X] T047 Verify no error handling blocks (Constitution Principle V - Fail Fast)

**Checkpoint**: All success criteria validated (SC-001 through SC-006)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - verify existing infrastructure and API key
- **User Story 1 (Phase 2)**: Depends on Setup completion, requires GeocodingTool from feature 005
- **User Story 2 (Phase 3)**: Depends on User Story 1 completion (extends execute() method)
- **Polish (Phase 4)**: Depends on User Story 2 completion

### Within User Story 1 (Phase 2)

Sequential execution order:
1. T004-T007: Create class skeleton and initialization
2. T008-T009: Implement location resolution via GeocodingTool
3. T010-T013: Implement API fetching (_fetch_weather)
4. T014-T019: Implement response parsing (_parse_current_weather)
5. T016: Implement temperature conversion helper (can be parallel with T014-T019)
6. T020: Add type hints (can be parallel with T004-T019)
7. T021-T024: Integrate with agent service (requires T004-T020 complete)

### Within User Story 2 (Phase 3)

Sequential execution order:
1. T025-T031: Implement forecast parsing (_parse_forecast)
2. T027: Implement timestamp conversion helper (can be parallel with T025-T031)
3. T032: Update execute() to conditionally include forecast
4. T033-T034: Update agent service for forecast queries

### Parallel Opportunities

- T016 (_celsius_to_fahrenheit) can be developed in parallel with T014-T019
- T027 (_timestamp_to_date) can be developed in parallel with T025-T031
- T020 (type hints) can be added in parallel with implementation tasks
- T035-T044 (manual validation tasks) can be done in parallel
- T045-T047 (verification tasks) can be done in parallel

---

## Parallel Example: User Story 1 Core Implementation

```bash
# These tasks can be worked on in parallel:
Task T014-T019: "Implement _parse_current_weather() with field extraction and conversions"
Task T016: "Implement _celsius_to_fahrenheit() static method"
Task T020: "Add type hints to all methods"

# Then these integration tasks (sequential):
Task T021: "Export WeatherTool in __init__.py"
Task T022-T024: "Register with agent service and add query detection"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: User Story 1 (T004-T024)
3. **STOP and VALIDATE**: Test current weather independently (T035-T038)
4. If MVP sufficient → **Done**
5. If forecast needed → Continue to Phase 3

### Incremental Delivery

This feature has two user stories (P1 MVP + P2), so implementation follows:

1. **MVP (P1)** → Current weather only (Phase 1 + Phase 2)
2. **Extended (P2)** → Add forecast capability (Phase 3)
3. **Polish** → Final validation (Phase 4)

Recommended approach: Implement MVP first, validate, then add forecast if needed.

---

## Detailed Task Descriptions

### T001-T003: Setup Verification

**T001**: Verify tools directory
```bash
ls -la src/tools/
# Should show: datetime_tool.py, user_info_tool.py, geocoding_tool.py, __init__.py
```

**T002**: Verify GeocodingTool available
```bash
python3 -c "from src.tools.geocoding_tool import GeocodingTool; print('OK')"
```

**T003**: Verify API key set
```bash
echo $OPENWEATHER_API_KEY
# Should print your API key (not empty)
```

**Why**: Ensures dependencies from feature 005 are present and API key configured
**Validates**: All prerequisites met before implementation

---

### T004-T007: Class Skeleton and Initialization

**T004**: Create class skeleton
```python
# src/tools/weather_tool.py
"""Weather tool for retrieving current conditions and forecasts."""

import json
import os
import urllib.request
from typing import Any, Optional
from urllib.error import HTTPError, URLError

from src.tools.geocoding_tool import GeocodingTool


class WeatherTool:
    """Tool that provides weather information for locations."""

    def __init__(self):
        """Initialize weather tool with geocoding tool and API key."""
        # TODO: Implement

    def execute(self, location: Optional[str] = None, include_forecast: bool = False) -> dict[str, Any]:
        """Returns weather information for a location or current location."""
        # TODO: Implement
```

**T005-T006**: Implement initialization
```python
def __init__(self):
    """Initialize weather tool with geocoding tool and API key."""
    self.geocoding_tool = GeocodingTool()
    self.api_key = os.getenv("OPENWEATHER_API_KEY")
    if not self.api_key:
        raise ValueError("OPENWEATHER_API_KEY environment variable not set")
```

**Why**: Establishes class structure and validates prerequisites
**Validates**: API key required, GeocodingTool accessible

---

### T008-T009: Location Resolution

```python
def execute(self, location: Optional[str] = None, include_forecast: bool = False) -> dict[str, Any]:
    """Returns weather information for a location or current location."""
    # Get coordinates via geocoding tool
    geo_data = self.geocoding_tool.execute(location)
    lat = geo_data["latitude"]
    lon = geo_data["longitude"]
    location_name = f"{geo_data.get('city', 'Unknown')}, {geo_data['country']}"

    # TODO: Fetch and parse weather data
```

**Why**: Reuses GeocodingTool for location → coordinates conversion
**Validates**: Location resolution works for both current location and specified locations

---

### T010-T013: API Fetching

```python
def _fetch_weather(self, lat: float, lon: float) -> dict[str, Any]:
    """Fetch weather data from OpenWeatherMap API."""
    url = (
        f"https://api.openweathermap.org/data/3.0/onecall?"
        f"lat={lat}&lon={lon}&appid={self.api_key}&units=metric"
        f"&exclude=minutely,hourly,alerts"
    )
    request = urllib.request.Request(url, headers={'User-Agent': 'ShopTalk/1.0'})
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode('utf-8'))
```

**Why**: Fetches weather data from OpenWeatherMap using stdlib urllib
**Validates**: API call works, JSON parsing succeeds

---

### T014-T019: Current Weather Parsing

```python
def _parse_current_weather(self, data: dict, location_name: str, lat: float, lon: float) -> dict[str, Any]:
    """Parse current weather from API response."""
    current = data["current"]
    temp_c = current["temp"]
    feels_like_c = current["feels_like"]
    wind_speed_ms = current["wind_speed"]

    return {
        "temperature_celsius": temp_c,
        "temperature_fahrenheit": self._celsius_to_fahrenheit(temp_c),
        "feels_like_celsius": feels_like_c,
        "feels_like_fahrenheit": self._celsius_to_fahrenheit(feels_like_c),
        "conditions": current["weather"][0]["description"].title(),
        "humidity": current["humidity"],
        "wind_speed_kph": wind_speed_ms * 3.6,
        "wind_speed_mph": wind_speed_ms * 2.237,
        "location_name": location_name,
        "coordinates": {"latitude": lat, "longitude": lon}
    }

@staticmethod
def _celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return (celsius * 9/5) + 32
```

**Why**: Extracts and formats current weather data with unit conversions
**Validates**: All required fields present, temperatures in both C and F, wind in both units

---

### T025-T031: Forecast Parsing (User Story 2)

```python
def _parse_forecast(self, data: dict) -> list[dict[str, Any]]:
    """Parse 5-day forecast from API response."""
    daily = data["daily"][:5]  # First 5 days
    forecast = []

    for day in daily:
        temp_high_c = day["temp"]["max"]
        temp_low_c = day["temp"]["min"]
        wind_speed_ms = day["wind_speed"]

        forecast.append({
            "date": self._timestamp_to_date(day["dt"]),
            "high_temp_celsius": temp_high_c,
            "high_temp_fahrenheit": self._celsius_to_fahrenheit(temp_high_c),
            "low_temp_celsius": temp_low_c,
            "low_temp_fahrenheit": self._celsius_to_fahrenheit(temp_low_c),
            "conditions": day["weather"][0]["description"].title(),
            "humidity": day["humidity"],
            "wind_speed_kph": wind_speed_ms * 3.6,
            "wind_speed_mph": wind_speed_ms * 2.237
        })

    return forecast

@staticmethod
def _timestamp_to_date(timestamp: int) -> str:
    """Convert Unix timestamp to ISO date string."""
    from datetime import datetime, timezone
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime('%Y-%m-%d')
```

**Why**: Extracts 5-day forecast with high/low temps and conditions
**Validates**: Forecast array with 5 days, all temperatures converted

---

### T021-T024: Agent Integration

Update `src/tools/__init__.py`:
```python
from src.tools.weather_tool import WeatherTool

__all__ = [..., "WeatherTool"]
```

Update `src/services/agent_service.py`:
```python
from src.tools.weather_tool import WeatherTool

# In system_prompt:
"\n- weather_tool(location, include_forecast): Get current weather and optional forecast"

# Add weather detection:
weather_patterns = [
    r'what\s+(?:is\s+)?(?:the\s+)?weather',
    r'is\s+it\s+raining',
    r'(?:what|how)\s+(?:is\s+)?(?:the\s+)?temperature',
    r'what.*forecast',
    r'weather\s+(?:this\s+)?(?:week|today|tomorrow)',
]
```

**Why**: Makes tool accessible to agent for weather queries
**Validates**: Agent can call weather tool when prompted

---

### T035-T044: Manual Validation

Test each acceptance scenario from spec.md:
1. "What's the weather?" → current location weather
2. "What's the weather in Tokyo?" → Tokyo weather
3. "Is it raining in London?" → precipitation status
4. "What's the temperature?" → temperature retrieval
5. "What's the forecast?" → 5-day forecast
6. "Will it rain tomorrow?" → next-day forecast
7. Verify temperature values in both C and F
8. Verify wind speed in both km/h and mph
9. Verify execution time (<3 seconds)
10. Verify data matches OpenWeatherMap website

**Why**: Validates all success criteria (SC-001 through SC-006)
**Validates**: Feature meets all requirements

---

### T045-T047: Constitution Compliance

- **T045**: One class per file ✓
- **T046**: Type hints on all methods ✓
- **T047**: No error handling (fail fast) ✓

**Why**: Constitution compliance before completion
**Validates**: All gates pass

---

## Notes

- Total tasks: 47 (24 for US1, 10 for US2, 13 validation/polish)
- Estimated time: 4-6 hours for experienced developer
- External dependency: OpenWeatherMap API (free tier, requires API key)
- Internal dependency: GeocodingTool from feature 005
- No tests required (prototype - Constitution Principle I)
- No error handling required (fail fast - Constitution Principle V)
- Two user stories: US1 (P1 MVP) current weather, US2 (P2) forecast
- MVP = US1 only (current weather retrieval)

## Task Summary by Phase

- **Phase 1 (Setup)**: 3 tasks
- **Phase 2 (User Story 1 - Current Weather)**: 21 tasks
- **Phase 3 (User Story 2 - Forecast)**: 10 tasks
- **Phase 4 (Polish & Validation)**: 13 tasks
- **Total**: 47 tasks

## Parallel Opportunities

- Phase 1: T001-T003 can all be verified in parallel
- Phase 2: T016 (_celsius_to_fahrenheit) parallel with T014-T019
- Phase 2: T020 (type hints) parallel with implementation
- Phase 3: T027 (_timestamp_to_date) parallel with T025-T031
- Phase 4: T035-T044 all parallel (manual validation tasks), T045-T047 parallel

**Maximum parallelization**: 3-4 concurrent tasks (during implementation and validation phases)
