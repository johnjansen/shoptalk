# Research: Weather Tool

**Feature**: 006-weather-tool
**Date**: 2026-02-13
**Status**: Complete

## Research Questions

### Q1: Which weather API to use?

**Decision**: Use **OpenWeatherMap** API (One Call API 3.0)

**Rationale**:
- Free tier available (1000 calls/day, sufficient for prototype)
- Comprehensive data: current weather + forecasts in single call
- Returns temperature in multiple units (C, F, K) directly (no manual conversion)
- Well-documented, reliable, widely used
- Simple REST API with JSON response
- Requires API key but easy to sign up (free tier)
- Single endpoint for both current weather and forecast (efficient)
- Returns 8-day forecast (meets P2 requirement for 3-5 days)

**Alternatives Considered**:
1. **WeatherAPI.com**: Good free tier (1M calls/month), but separate endpoints for current vs forecast
2. **Tomorrow.io**: Advanced features, but complex API, limited free tier
3. **Open-Meteo**: No API key required, but less comprehensive data, separate calls for current vs forecast

**Implementation Example**:
```python
import urllib.request
import json

# One Call API 3.0 endpoint
url = f"https://api.openweathermap.org/data/3.0/onecall?lat={lat}&lon={lon}&appid={api_key}&units=metric"

with urllib.request.urlopen(url) as response:
    data = json.loads(response.read())

# Returns: current weather + hourly (48h) + daily (8 days) forecast in one call
```

**API Key Handling**:
- User must provide API key via environment variable `OPENWEATHER_API_KEY`
- Free tier: https://openweathermap.org/price (1000 calls/day)
- Fail fast if API key not set (no graceful degradation per Constitution)

### Q2: HTTP library (urllib vs requests)?

**Decision**: Use **urllib** from Python standard library

**Rationale**:
- Already available in Python stdlib (no external dependency)
- Consistent with project pattern (features 003, 004, 005 all use stdlib)
- Sufficient for simple GET requests to REST APIs
- Constitution emphasis on stdlib usage
- Lower complexity for prototype
- `urllib.request.urlopen()` handles HTTP/HTTPS transparently
- JSON parsing via stdlib `json` module

**Alternatives Considered**:
1. **requests library**: More user-friendly, better error messages, but adds external dependency (breaks pattern)
2. **httpx**: Modern async support, but overkill for simple sync requests

**Implementation Pattern**:
```python
import urllib.request
import json
from urllib.error import HTTPError, URLError

def _fetch_json(url: str) -> dict:
    """Fetch JSON from URL using urllib."""
    request = urllib.request.Request(url, headers={'User-Agent': 'ShopTalk/1.0'})
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode('utf-8'))
```

### Q3: How to integrate with feature 005 geocoding tool?

**Decision**: Import and call GeocodingTool directly to get coordinates

**Rationale**:
- WeatherTool needs coordinates (lat, lon) for API call
- GeocodingTool provides coordinates from location names
- Direct import and instantiation (simple, no service layer needed for prototype)
- Supports both use cases:
  - "What's the weather?" → GeocodingTool.execute() → current location coordinates
  - "What's the weather in Tokyo?" → GeocodingTool.execute("Tokyo") → Tokyo coordinates
- Clean separation of concerns (geocoding vs weather)

**Implementation Pattern**:
```python
from src.tools.geocoding_tool import GeocodingTool

class WeatherTool:
    def __init__(self):
        self.geocoding_tool = GeocodingTool()

    def execute(self, location: Optional[str] = None, include_forecast: bool = False) -> dict[str, Any]:
        # Get coordinates via geocoding tool
        if location:
            geo_data = self.geocoding_tool.execute(location)
        else:
            geo_data = self.geocoding_tool.execute()  # Current location

        lat = geo_data["latitude"]
        lon = geo_data["longitude"]

        # Fetch weather for coordinates
        weather_data = self._fetch_weather(lat, lon, include_forecast)
        return weather_data
```

### Q4: Temperature conversion - API provides or manual?

**Decision**: Use API's built-in unit support (no manual conversion)

**Rationale**:
- OpenWeatherMap supports `units=metric` (Celsius) and `units=imperial` (Fahrenheit) parameters
- Can make two API calls or request both in single call by using `units=metric` and calculating F manually
- **Simplest approach**: Use `units=metric` for API call, manually convert C → F for display
- Formula: F = (C × 9/5) + 32
- Avoids making two API calls
- Ensures consistency (both from same data point)

**Implementation**:
```python
def _celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return (celsius * 9/5) + 32

def _parse_weather_response(data: dict) -> dict[str, Any]:
    """Parse OpenWeatherMap response to standard format."""
    current = data['current']
    temp_c = current['temp']
    temp_f = self._celsius_to_fahrenheit(temp_c)

    return {
        'temperature_celsius': temp_c,
        'temperature_fahrenheit': temp_f,
        # ... other fields
    }
```

### Q5: Forecast structure (how many days, what format)?

**Decision**: Return 3-5 day forecast from OpenWeatherMap daily forecast

**Rationale**:
- OpenWeatherMap One Call API 3.0 provides 8-day daily forecast
- Slice to 3-5 days for prototype (configurable)
- Each day includes: date, high temp, low temp, conditions, humidity, wind
- Return as array of dictionaries (consistent with agent tool pattern)
- Default to 5 days (meets P2 requirement, common forecast length)

**Forecast Structure**:
```python
{
    'forecast_days': [
        {
            'date': '2026-02-14',  # ISO format
            'high_temp_celsius': 25.0,
            'high_temp_fahrenheit': 77.0,
            'low_temp_celsius': 15.0,
            'low_temp_fahrenheit': 59.0,
            'conditions': 'Partly Cloudy',
            'humidity': 65,
            'wind_speed_kph': 15.0,
            'wind_speed_mph': 9.3
        },
        # ... 4 more days
    ]
}
```

### Q6: Error handling strategy for API failures?

**Decision**: Fail fast - let exceptions bubble up (Constitution Principle V)

**Rationale**:
- Per Constitution Principle V, no error handling required
- If OpenWeatherMap API fails → HTTPError bubbles up
- If API key missing → fail immediately with clear message
- If geocoding fails → error from GeocodingTool bubbles up
- If coordinates invalid → API returns error, bubbles up
- Loud failures provide immediate feedback during development

**No try/except needed**:
```python
# Correct (fail fast):
def execute(self, location: Optional[str] = None, include_forecast: bool = False) -> dict[str, Any]:
    geo_data = self.geocoding_tool.execute(location)  # May raise - OK
    weather_data = self._fetch_weather(geo_data['latitude'], geo_data['longitude'])  # May raise - OK
    return self._parse_response(weather_data)

# Incorrect (don't do this for prototype):
def execute(self, location: Optional[str] = None) -> dict[str, Any]:
    try:
        geo_data = self.geocoding_tool.execute(location)
    except Exception:
        return {"error": "failed"}  # ❌ Silent failure
```

### Q7: Caching strategy?

**Decision**: No caching for prototype

**Rationale**:
- Constitution Principle I (Prototype Velocity): skip complexity
- Weather data is time-sensitive (changes frequently)
- Free tier limit (1000 calls/day) sufficient for prototype usage
- Each query gets fresh data (per spec FR-005)
- If needed later: add simple time-based cache (e.g., 10-minute TTL)

**Future consideration** (not for prototype):
```python
# NOT implementing this for prototype
_cache = {}
_cache_ttl = 600  # 10 minutes

def _get_cached_weather(lat, lon):
    cache_key = f"{lat},{lon}"
    if cache_key in _cache:
        data, timestamp = _cache[cache_key]
        if time.time() - timestamp < _cache_ttl:
            return data
    return None
```

### Q8: Rate limiting considerations?

**Decision**: No rate limiting for prototype - rely on API fair use

**Rationale**:
- OpenWeatherMap free tier: 1000 calls/day (~42 calls/hour)
- For prototype with single user, unlikely to hit limits
- If limit exceeded, API returns 429 error → bubbles up (fail fast)
- Constitution Principle I (Prototype Velocity): skip complexity for now

**API Rate Limits**:
- Free tier: 60 calls/minute, 1,000,000 calls/month
- If exceeded: HTTP 429 Too Many Requests
- Fail fast: let error bubble up

## Best Practices

### OpenWeatherMap API Best Practices

1. **API Key in environment variable**: `OPENWEATHER_API_KEY`
2. **Use One Call API 3.0**: Single call for current + forecast
3. **Specify units**: `units=metric` for Celsius (convert to F manually)
4. **Timeout requests**: Set 5-second timeout for API calls
5. **User-Agent header**: Identify application

### API URLs

**OpenWeatherMap One Call API 3.0**:
```
https://api.openweathermap.org/data/3.0/onecall?lat={lat}&lon={lon}&appid={api_key}&units=metric&exclude=minutely,hourly,alerts
```

**Parameters**:
- `lat`, `lon`: Coordinates from GeocodingTool
- `appid`: API key from environment variable
- `units=metric`: Get Celsius (convert to F manually)
- `exclude=minutely,hourly,alerts`: Reduce response size (only need current + daily)

### Response Parsing

**OpenWeatherMap Response** (example for Paris):
```json
{
    "current": {
        "dt": 1707859200,
        "temp": 15.5,
        "feels_like": 14.2,
        "humidity": 65,
        "wind_speed": 5.5,
        "weather": [
            {
                "main": "Clouds",
                "description": "scattered clouds"
            }
        ]
    },
    "daily": [
        {
            "dt": 1707912000,
            "temp": {
                "min": 12.0,
                "max": 18.5
            },
            "humidity": 70,
            "wind_speed": 6.2,
            "weather": [
                {
                    "main": "Rain",
                    "description": "light rain"
                }
            ]
        }
        // ... 7 more days
    ]
}
```

## Implementation Decisions Summary

| Decision Point | Choice | Rationale |
|----------------|--------|-----------|
| Weather API | OpenWeatherMap One Call API 3.0 | Free, comprehensive (current + forecast), single call |
| HTTP Library | urllib (stdlib) | No external dependency, sufficient for simple GET |
| Geocoding Integration | Import GeocodingTool directly | Simple, clean separation of concerns |
| Temperature Units | API units=metric, manual C→F | Single API call, consistent data |
| Forecast Length | 5 days (from 8-day forecast) | Meets P2 requirement, common length |
| Data Structure | dict[str, Any] with current + forecast | Consistent with other tools, JSON-compatible |
| Error Handling | Fail fast (no try/except) | Constitution Principle V |
| Caching | None for prototype | Rely on fresh data, avoid complexity |
| Rate Limiting | None for prototype | Rely on fair use, fail fast if exceeded |
| API Key | Environment variable OPENWEATHER_API_KEY | Standard practice, fail fast if missing |

## No Further Research Required

All technical decisions made. Ready for data model and implementation.
