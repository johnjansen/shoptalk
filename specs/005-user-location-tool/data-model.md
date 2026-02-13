# Data Model: Geocoding Tool

**Feature**: 005-user-location-tool
**Date**: 2026-02-13

## Entities

### GeocodingTool

**Purpose**: Provides geographic coordinate information for location names (forward geocoding) or current location (IP geolocation) when called by the agent.

**Type**: Tool (stateless service with external API dependencies)

**Attributes**:
- None (stateless tool with no configuration)

**Methods**:

```python
def execute(location: Optional[str] = None) -> dict[str, Any]:
    """
    Get geographic information for a location or current location.

    Args:
        location: Optional location string (city, place, address, zip code).
                 If None, detects current location via IP geolocation.
                 Examples: "Paris", "Tokyo, Japan", "10001", "Eiffel Tower"

    Returns:
        dict[str, Any]: Dictionary containing geographic information with keys:
            - latitude: float - Geographic latitude coordinate
            - longitude: float - Geographic longitude coordinate
            - city: str - City name (may be None for some locations)
            - region: str - State/province/region name (may be None)
            - country: str - Country name
            - country_code: str - ISO 3166-1 alpha-2 country code
            - timezone: str - IANA timezone identifier (may be None for geocoded locations)
            - formatted_address: str - Human-readable address string (may be None)

    Example (forward geocoding):
        >>> tool = GeocodingTool()
        >>> tool.execute("Paris")
        {
            'latitude': 48.8588897,
            'longitude': 2.3200410217200766,
            'city': 'Paris',
            'region': 'Île-de-France',
            'country': 'France',
            'country_code': 'fr',
            'timezone': None,
            'formatted_address': 'Paris, Île-de-France, France métropolitaine, France'
        }

    Example (current location):
        >>> tool = GeocodingTool()
        >>> tool.execute()
        {
            'latitude': 37.7749,
            'longitude': -122.4194,
            'city': 'San Francisco',
            'region': 'California',
            'country': 'United States',
            'country_code': 'US',
            'timezone': 'America/Los_Angeles',
            'formatted_address': 'San Francisco, CA, United States'
        }
    """
```

**Implementation Notes**:
- Uses Nominatim (OpenStreetMap) API for forward geocoding (location name → coordinates)
- Uses ip-api.com API for IP geolocation (current location detection)
- HTTP requests via `urllib.request` from Python stdlib
- Returns dictionary with standardized keys across both APIs
- Optional fields (timezone, city, region, formatted_address) may be None
- No caching - each call makes fresh API request
- No rate limiting for prototype (relies on fair use: Nominatim 1 req/sec, ip-api 45 req/min)
- User-Agent header required for Nominatim API compliance

**Dependencies**:
- Python standard library: `urllib.request`, `urllib.error`, `json`
- External APIs (free tier, no keys):
  - Nominatim: `https://nominatim.openstreetmap.org/search`
  - ip-api.com: `http://ip-api.com/json/`

**File Location**: `src/tools/geocoding_tool.py`

**Constitution Compliance**:
- ✓ One class per file (Principle II)
- ✓ Type hints on all methods (Principle III)
- ✓ No error handling (Principle V - Fail Fast)
- ✓ No external dependencies beyond stdlib (Principle IV - uv managed)

## Entity Relationships

No direct relationships with other entities. GeocodingTool can be called by other tools (e.g., weather tool) but has no dependencies on them.

## Data Flow

### Forward Geocoding Flow

```text
User Query: "Where is Paris?" or "What are the coordinates for Tokyo?"
    ↓
Agent interprets query
    ↓
Agent calls GeocodingTool.execute("Paris")
    ↓
GeocodingTool constructs Nominatim API URL with location parameter
    ↓
Makes HTTP GET request to Nominatim API via urllib
    ↓
Parses JSON response from Nominatim
    ↓
Extracts: lat, lon, display_name, address components
    ↓
Normalizes to standard dict structure
    ↓
Returns dictionary: {"latitude": 48.858, "longitude": 2.320, "city": "Paris", ...}
    ↓
Agent formats response for user
    ↓
User sees: "Paris is located at 48.858°N, 2.320°E in France"
```

### Current Location Flow

```text
User Query: "Where am I?" or "What's my current location?"
    ↓
Agent interprets query
    ↓
Agent calls GeocodingTool.execute() or GeocodingTool.execute(None)
    ↓
GeocodingTool makes HTTP GET request to ip-api.com via urllib
    ↓
ip-api.com detects requesting IP address and geolocates it
    ↓
Parses JSON response from ip-api.com
    ↓
Extracts: lat, lon, city, regionName, country, countryCode, timezone
    ↓
Normalizes to standard dict structure
    ↓
Returns dictionary: {"latitude": 37.7749, "longitude": -122.4194, "city": "San Francisco", ...}
    ↓
Agent formats response for user
    ↓
User sees: "You are in San Francisco, California, United States (37.7749°N, 122.4194°W)"
```

## State Management

**Stateless**: No state stored between calls. Each invocation makes fresh API request to external services.

## Validation Rules

None. Tool returns whatever the external APIs report. API failures bubble up (fail fast per Constitution).

## Error Conditions

**Fail Fast** (per Constitution Principle V):
- If Nominatim API fails (network error, invalid response) → `HTTPError` or `URLError` bubbles up
- If ip-api.com fails (network error, invalid response) → `HTTPError` or `URLError` bubbles up
- If location not found → Nominatim returns empty list `[]` → will cause error on parse (acceptable)
- If JSON parsing fails → `json.JSONDecodeError` bubbles up
- No try/except blocks, no error recovery

## Performance Characteristics

- **Execution Time**: 500ms - 2 seconds (dominated by API latency)
  - Network round-trip: 100-500ms per API call
  - API processing: 100-500ms per API call
  - JSON parsing: <5ms
  - Dict construction: <1ms
- **Memory**: ~2-5KB per response (JSON payload from API)
- **CPU**: Negligible (network I/O bound)
- **Meets Requirement**: SC-003 (<2 seconds for geocoding lookups) ✓

## Sample Output

### Forward Geocoding Examples

**Paris, France**:
```python
{
    "latitude": 48.8588897,
    "longitude": 2.3200410217200766,
    "city": "Paris",
    "region": "Île-de-France",
    "country": "France",
    "country_code": "fr",
    "timezone": None,
    "formatted_address": "Paris, Île-de-France, France métropolitaine, France"
}
```

**New York City, USA**:
```python
{
    "latitude": 40.7127281,
    "longitude": -74.0060152,
    "city": "New York",
    "region": "New York",
    "country": "United States",
    "country_code": "us",
    "timezone": None,
    "formatted_address": "New York, United States"
}
```

**Tokyo, Japan**:
```python
{
    "latitude": 35.6821936,
    "longitude": 139.762221,
    "city": "Tokyo",
    "region": "Tokyo",
    "country": "Japan",
    "country_code": "jp",
    "timezone": None,
    "formatted_address": "Tokyo, Japan"
}
```

### Current Location Examples

**San Francisco, California**:
```python
{
    "latitude": 37.7749,
    "longitude": -122.4194,
    "city": "San Francisco",
    "region": "California",
    "country": "United States",
    "country_code": "US",
    "timezone": "America/Los_Angeles",
    "formatted_address": "San Francisco, California, United States"
}
```

**London, UK**:
```python
{
    "latitude": 51.5074,
    "longitude": -0.1278,
    "city": "London",
    "region": "England",
    "country": "United Kingdom",
    "country_code": "GB",
    "timezone": "Europe/London",
    "formatted_address": "London, England, United Kingdom"
}
```

All outputs follow the same structure with consistent key names across both forward geocoding and IP geolocation.

## Data Structure Type Hints

```python
from typing import Optional, Any

# Return type:
dict[str, Any]  # Keys are strings, values vary (float for coordinates, str for others, None for optional fields)

# Method annotation:
def execute(self, location: Optional[str] = None) -> dict[str, Any]:
    ...
```

## JSON Serialization

The dictionary is JSON-serializable without any custom encoding:
```python
import json

location_info = tool.execute("Paris")
json_string = json.dumps(location_info, indent=2)
# Agent can parse this easily
```

Example JSON:
```json
{
  "latitude": 48.8588897,
  "longitude": 2.3200410217200766,
  "city": "Paris",
  "region": "Île-de-France",
  "country": "France",
  "country_code": "fr",
  "timezone": null,
  "formatted_address": "Paris, Île-de-France, France métropolitaine, France"
}
```

## Implementation Skeleton

```python
"""Geocoding tool for converting location names to coordinates."""

import json
import urllib.request
from typing import Any, Optional
from urllib.error import HTTPError, URLError


class GeocodingTool:
    """Tool that provides geographic coordinate information for locations."""

    def execute(self, location: Optional[str] = None) -> dict[str, Any]:
        """Returns geographic information for a location or current location."""
        if location is None:
            return self._get_current_location()
        else:
            return self._geocode_location(location)

    def _get_current_location(self) -> dict[str, Any]:
        """Get current location via IP geolocation."""
        url = "http://ip-api.com/json/"
        data = self._fetch_json(url)
        return self._parse_ip_api_response(data)

    def _geocode_location(self, location: str) -> dict[str, Any]:
        """Geocode a location name to coordinates."""
        url = f"https://nominatim.openstreetmap.org/search?q={location}&format=json&limit=1"
        data = self._fetch_json(url)
        return self._parse_nominatim_response(data)

    def _fetch_json(self, url: str) -> dict[str, Any]:
        """Fetch JSON from URL using urllib."""
        request = urllib.request.Request(
            url,
            headers={'User-Agent': 'ShopTalk/1.0'}
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            return json.loads(response.read().decode('utf-8'))

    def _parse_nominatim_response(self, data: list) -> dict[str, Any]:
        """Parse Nominatim API response to standard format."""
        # Implementation details...
        pass

    def _parse_ip_api_response(self, data: dict) -> dict[str, Any]:
        """Parse ip-api.com response to standard format."""
        # Implementation details...
        pass
```
