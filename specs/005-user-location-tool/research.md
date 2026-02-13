# Research: Geocoding Tool

**Feature**: 005-user-location-tool
**Date**: 2026-02-13
**Status**: Complete

## Research Questions

### Q1: Which geocoding API to use for forward geocoding?

**Decision**: Use **Nominatim** (OpenStreetMap) API

**Rationale**:
- Free and open-source (no API keys required)
- Comprehensive coverage worldwide
- Returns JSON with coordinates, address components, timezone
- Simple REST API: `https://nominatim.openstreetmap.org/search?q={location}&format=json`
- No rate limit for reasonable use (1 request/second guideline)
- Well-documented, reliable, community-maintained
- Meets all requirements (FR-004, FR-005, FR-006)

**Alternatives Considered**:
1. **LocationIQ**: Requires API key, free tier limited (5000 requests/day), better rate limits
2. **Geocodio**: US/Canada only, requires API key, not worldwide
3. **Google Geocoding API**: Requires API key and billing, overkill for prototype
4. **Mapbox Geocoding**: Requires API key, commercial focus

**Implementation Example**:
```python
import urllib.request
import json

url = "https://nominatim.openstreetmap.org/search?q=Paris&format=json&limit=1"
with urllib.request.urlopen(url) as response:
    data = json.loads(response.read())
# Returns: [{"lat": "48.8588897", "lon": "2.3200410217200766", "display_name": "Paris, ...", ...}]
```

### Q2: Which IP geolocation API for current location detection?

**Decision**: Use **ip-api.com** for current location

**Rationale**:
- Free tier: no API key required
- Returns JSON with city, country, timezone, coordinates
- Simple REST API: `http://ip-api.com/json/` (auto-detects requesting IP)
- 45 requests/minute free tier (sufficient for prototype)
- Returns all needed fields: lat, lon, city, country, timezone
- Lightweight, fast responses

**Alternatives Considered**:
1. **ipinfo.io**: Requires API key (free tier available), 50k requests/month
2. **ipgeolocation.io**: Requires API key, more complex setup
3. **ipstack.com**: Requires API key, commercial focus

**Implementation Example**:
```python
import urllib.request
import json

url = "http://ip-api.com/json/"
with urllib.request.urlopen(url) as response:
    data = json.loads(response.read())
# Returns: {"lat": 37.7749, "lon": -122.4194, "city": "San Francisco", "country": "United States", "timezone": "America/Los_Angeles", ...}
```

### Q3: Use urllib (stdlib) or requests library?

**Decision**: Use **urllib** from Python standard library

**Rationale**:
- Already available in Python stdlib (no new dependency)
- Sufficient for simple GET requests to REST APIs
- Consistent with project's constitution emphasis on stdlib usage (features 003, 004)
- Lower complexity for prototype
- `urllib.request.urlopen()` handles HTTP/HTTPS transparently
- JSON parsing via stdlib `json` module

**Alternatives Considered**:
1. **requests library**: More user-friendly, better error messages, but adds external dependency
2. **httpx**: Modern async support, but overkill for simple sync requests
3. **aiohttp**: Async only, adds complexity

**Implementation Pattern**:
```python
import urllib.request
import json
from urllib.error import HTTPError, URLError

def _fetch_json(url: str) -> dict:
    """Fetch JSON from URL using urllib."""
    request = urllib.request.Request(
        url,
        headers={'User-Agent': 'ShopTalk/1.0'}  # Good practice for API calls
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode('utf-8'))
```

### Q4: How to structure the tool class?

**Decision**: Single class with `execute(location: Optional[str] = None)` method

**Rationale**:
- One class per file (Constitution Principle II)
- Optional parameter elegantly handles both use cases:
  - `execute("Paris")` → forward geocoding (US1-P1)
  - `execute()` or `execute(None)` → current location (US2-P2)
- Returns consistent dict structure for both cases
- Follows existing tool pattern (datetime_tool, user_info_tool)

**Method Signature**:
```python
def execute(self, location: Optional[str] = None) -> dict[str, Any]:
    """
    Get geographic information for a location or current location.

    Args:
        location: Optional location string (city, place, address, zip).
                 If None, detects current location via IP geolocation.

    Returns:
        dict with keys: latitude, longitude, city, country, country_code,
                       region, timezone, formatted_address
    """
```

### Q5: What data structure to return?

**Decision**: Return Python dict with consistent keys for both geocoding and IP geolocation

**Rationale**:
- Consistent with other tools (datetime, user_info)
- Easily convertible to JSON (meets FR-009)
- Type hint: `Dict[str, Any]` or `dict[str, Any]` (Python 3.9+)
- Standardized keys regardless of API source
- Can be used by other tools (weather tool will need coordinates)

**Standardized Structure**:
```python
{
    "latitude": float,        # Required
    "longitude": float,       # Required
    "city": str,             # Optional (may be None)
    "region": str,           # Optional (state/province)
    "country": str,          # Required
    "country_code": str,     # Required (ISO 3166-1 alpha-2)
    "timezone": str,         # Required (IANA timezone)
    "formatted_address": str # Optional (human-readable)
}
```

### Q6: How to handle timezone information?

**Decision**: Extract timezone from API responses, use IANA timezone identifiers

**Rationale**:
- Nominatim returns coordinates, can infer timezone from coordinates
- ip-api.com returns timezone directly in response
- Use IANA format: "America/Los_Angeles", "Europe/Paris", "Asia/Tokyo"
- For Nominatim results without timezone, could use coordinates with timezonefinder library (but adds dependency)
- **Simplification for prototype**: Use ip-api response format, accept timezone may not be available from Nominatim

**Handling**:
```python
# From ip-api.com response:
timezone = data.get("timezone", "UTC")  # Default to UTC if missing

# From Nominatim response:
# Nominatim doesn't return timezone directly
# Options:
# 1. Use timezonefinder library (adds dependency) - NOT for prototype
# 2. Leave timezone as None or "unknown" - ACCEPTABLE for prototype
# 3. Use separate timezone API (adds complexity) - NOT for prototype
timezone = None  # For geocoding, timezone optional
```

### Q7: Error handling strategy for API failures?

**Decision**: Fail fast - let exceptions bubble up (Constitution Principle V)

**Rationale**:
- Per Constitution Principle V, no error handling required
- If Nominatim API fails → HTTPError bubbles up
- If ip-api.com fails → URLError bubbles up
- If location not found → return empty list or None (Nominatim returns [])
- Loud failures provide immediate feedback during development

**No try/except needed**:
```python
# Correct (fail fast):
def execute(self, location: Optional[str] = None) -> dict[str, Any]:
    if location is None:
        data = self._get_current_location()  # May raise HTTPError - OK
    else:
        data = self._geocode_location(location)  # May raise HTTPError - OK
    return self._parse_response(data)

# Incorrect (don't do this for prototype):
def execute(self, location: Optional[str] = None) -> dict[str, Any]:
    try:
        data = self._get_current_location()
    except Exception:
        return {"error": "failed"}  # ❌ Silent failure
```

### Q8: Rate limiting considerations?

**Decision**: No rate limiting for prototype - rely on API fair use

**Rationale**:
- Nominatim guideline: 1 request/second
- ip-api.com: 45 requests/minute
- For prototype with single user, unlikely to hit limits
- If needed later: add simple delay between requests
- Constitution Principle I (Prototype Velocity): skip complexity for now

**Future consideration** (not for prototype):
```python
import time
_last_request_time = 0

def _rate_limit():
    global _last_request_time
    now = time.time()
    if now - _last_request_time < 1.0:  # 1 second between requests
        time.sleep(1.0 - (now - _last_request_time))
    _last_request_time = time.time()
```

## Best Practices

### Nominatim API Best Practices

1. **User-Agent header required**: Always set User-Agent to identify your application
   ```python
   headers = {'User-Agent': 'ShopTalk/1.0 (prototype geocoding tool)'}
   ```

2. **Respect 1 req/second guideline**: Don't hammer the API
3. **Use format=json**: Simplest response format
4. **Limit results**: Add `&limit=1` to get top match only
5. **URL encoding**: Properly encode location strings (urllib handles this)

### API URLs

**Nominatim (Geocoding)**:
```
https://nominatim.openstreetmap.org/search?q={location}&format=json&limit=1
```

**ip-api.com (IP Geolocation)**:
```
http://ip-api.com/json/
```

### Response Parsing

**Nominatim Response** (example for "Paris"):
```json
[{
    "lat": "48.8588897",
    "lon": "2.3200410217200766",
    "display_name": "Paris, Île-de-France, France métropolitaine, France",
    "address": {
        "city": "Paris",
        "county": "Paris",
        "state": "Île-de-France",
        "country": "France",
        "country_code": "fr"
    },
    "boundingbox": ["48.8155622", "48.9021560", "2.2242191", "2.4699099"]
}]
```

**ip-api.com Response** (example):
```json
{
    "status": "success",
    "country": "United States",
    "countryCode": "US",
    "region": "CA",
    "regionName": "California",
    "city": "San Francisco",
    "zip": "94102",
    "lat": 37.7749,
    "lon": -122.4194,
    "timezone": "America/Los_Angeles",
    "isp": "Comcast Cable",
    "org": "Comcast Cable Communications",
    "as": "AS7922 Comcast Cable Communications, LLC"
}
```

## Implementation Decisions Summary

| Decision Point | Choice | Rationale |
|----------------|--------|-----------|
| Geocoding API | Nominatim (OpenStreetMap) | Free, no API key, worldwide coverage |
| IP Geolocation | ip-api.com | Free, no API key, returns all needed fields |
| HTTP Library | urllib (stdlib) | No external dependency, sufficient for simple GET |
| Data Structure | dict[str, Any] | Consistent with other tools, JSON-compatible |
| Class Structure | Single class with optional parameter | Handles both use cases cleanly |
| Error Handling | Fail fast (no try/except) | Constitution Principle V |
| Rate Limiting | None for prototype | Rely on fair use, add later if needed |
| Timezone | From ip-api; optional for Nominatim | Acceptable for prototype |

## No Further Research Required

All technical decisions made. Ready for data model and implementation.
