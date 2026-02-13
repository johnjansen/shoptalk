# Data Model: Weather Tool

**Feature**: 006-weather-tool
**Date**: 2026-02-13

## Entities

### WeatherTool

**Purpose**: Provides current weather conditions and forecast information for locations when called by the agent.

**Type**: Tool (stateless service with external API dependencies)

**Attributes**:
- `geocoding_tool`: GeocodingTool instance (for location resolution)

**Methods**:

```python
def execute(location: Optional[str] = None, include_forecast: bool = False) -> dict[str, Any]:
    """
    Get weather information for a location or current location.

    Args:
        location: Optional location string (city, place, address).
                 If None, uses current location via geocoding tool.
                 Examples: "Paris", "Tokyo, Japan", "London"
        include_forecast: If True, includes 5-day forecast in response.
                         Defaults to False (current weather only).

    Returns:
        dict[str, Any]: Dictionary containing weather information with keys:
            **Current conditions (always present)**:
            - temperature_celsius: float - Current temperature in Celsius
            - temperature_fahrenheit: float - Current temperature in Fahrenheit
            - feels_like_celsius: float - "Feels like" temperature in Celsius
            - feels_like_fahrenheit: float - "Feels like" temperature in Fahrenheit
            - conditions: str - Weather description (e.g., "Partly Cloudy", "Light Rain")
            - humidity: int - Humidity percentage (0-100)
            - wind_speed_kph: float - Wind speed in km/h
            - wind_speed_mph: float - Wind speed in mph
            - location_name: str - Location name (from geocoding)
            - coordinates: dict - {"latitude": float, "longitude": float}

            **Forecast (only if include_forecast=True)**:
            - forecast_days: list[dict] - Array of 5 daily forecasts, each containing:
                - date: str - ISO date (YYYY-MM-DD)
                - high_temp_celsius: float - Daily high in Celsius
                - high_temp_fahrenheit: float - Daily high in Fahrenheit
                - low_temp_celsius: float - Daily low in Celsius
                - low_temp_fahrenheit: float - Daily low in Fahrenheit
                - conditions: str - Weather description
                - humidity: int - Average humidity percentage
                - wind_speed_kph: float - Wind speed in km/h
                - wind_speed_mph: float - Wind speed in mph

    Example (current weather only):
        >>> tool = WeatherTool()
        >>> tool.execute("Paris")
        {
            'temperature_celsius': 15.5,
            'temperature_fahrenheit': 59.9,
            'feels_like_celsius': 14.2,
            'feels_like_fahrenheit': 57.6,
            'conditions': 'Scattered Clouds',
            'humidity': 65,
            'wind_speed_kph': 19.8,
            'wind_speed_mph': 12.3,
            'location_name': 'Paris, France',
            'coordinates': {'latitude': 48.8588, 'longitude': 2.3200}
        }

    Example (current weather + forecast):
        >>> tool = WeatherTool()
        >>> tool.execute("Tokyo", include_forecast=True)
        {
            'temperature_celsius': 22.0,
            'temperature_fahrenheit': 71.6,
            ... (current weather fields),
            'forecast_days': [
                {
                    'date': '2026-02-14',
                    'high_temp_celsius': 25.0,
                    'high_temp_fahrenheit': 77.0,
                    'low_temp_celsius': 18.0,
                    'low_temp_fahrenheit': 64.4,
                    'conditions': 'Partly Cloudy',
                    'humidity': 60,
                    'wind_speed_kph': 15.0,
                    'wind_speed_mph': 9.3
                },
                ... (4 more days)
            ]
        }

    Example (current location):
        >>> tool = WeatherTool()
        >>> tool.execute()  # No location → uses current location
        {
            'temperature_celsius': 18.5,
            'temperature_fahrenheit': 65.3,
            ... (current weather for user's location)
        }
    """
```

**Implementation Notes**:
- Uses GeocodingTool (feature 005) for location → coordinates conversion
- Uses OpenWeatherMap One Call API 3.0 for weather data
- HTTP requests via `urllib.request` from Python stdlib
- Returns dictionary with standardized keys
- Temperature conversion: C → F using formula (C × 9/5) + 32
- Wind speed conversion: m/s → km/h (× 3.6), m/s → mph (× 2.237)
- No caching - each call makes fresh API request
- No rate limiting for prototype (relies on fair use: 1000 calls/day)
- API key from environment variable `OPENWEATHER_API_KEY`

**Dependencies**:
- Python standard library: `urllib.request`, `urllib.error`, `json`, `os` (for env var)
- External API: OpenWeatherMap One Call API 3.0 (free tier, requires API key)
- Internal dependency: GeocodingTool from feature 005

**File Location**: `src/tools/weather_tool.py`

**Constitution Compliance**:
- ✓ One class per file (Principle II)
- ✓ Type hints on all methods (Principle III)
- ✓ No error handling (Principle V - Fail Fast)
- ✓ No external dependencies beyond stdlib (Principle IV - uv managed)

## Entity Relationships

**Dependencies**:
- WeatherTool → GeocodingTool (uses for location resolution)
- GeocodingTool is independent, WeatherTool imports and instantiates it

## Data Flow

### Current Weather Flow (User Story 1)

```text
User Query: "What's the weather?" or "What's the weather in Paris?"
    ↓
Agent interprets query
    ↓
Agent calls WeatherTool.execute(location=None or "Paris", include_forecast=False)
    ↓
WeatherTool calls GeocodingTool.execute(location) to get coordinates
    ↓
GeocodingTool returns: {"latitude": 48.858, "longitude": 2.320, "city": "Paris", ...}
    ↓
WeatherTool extracts lat, lon from geocoding response
    ↓
WeatherTool constructs OpenWeatherMap API URL with coordinates
    ↓
Makes HTTP GET request to OpenWeatherMap via urllib
    ↓
Parses JSON response from OpenWeatherMap
    ↓
Extracts current weather data
    ↓
Converts temperatures (C → F)
    ↓
Converts wind speeds (m/s → km/h, mph)
    ↓
Returns dictionary: {"temperature_celsius": 15.5, "temperature_fahrenheit": 59.9, ...}
    ↓
Agent formats response for user
    ↓
User sees: "The weather in Paris is 15.5°C (59.9°F), Scattered Clouds, 65% humidity, 19.8 km/h wind"
```

### Forecast Flow (User Story 2)

```text
User Query: "What's the forecast?" or "What's the weather forecast for Tokyo?"
    ↓
Agent interprets query
    ↓
Agent calls WeatherTool.execute(location="Tokyo", include_forecast=True)
    ↓
WeatherTool calls GeocodingTool.execute("Tokyo") to get coordinates
    ↓
GeocodingTool returns coordinates for Tokyo
    ↓
WeatherTool makes API call to OpenWeatherMap (includes daily forecast)
    ↓
Parses JSON response (current + daily array)
    ↓
Extracts current weather + first 5 days from daily forecast
    ↓
Converts all temperatures (C → F)
    ↓
Converts all wind speeds (m/s → km/h, mph)
    ↓
Returns dictionary with current + forecast_days array
    ↓
Agent formats response for user
    ↓
User sees: "Tokyo forecast: Today 22°C, Tomorrow 25/18°C (Partly Cloudy), ..."
```

## State Management

**Stateless**: No state stored between calls. Each invocation:
1. Calls GeocodingTool for fresh coordinates
2. Makes fresh API request to OpenWeatherMap
3. Returns weather data

## Validation Rules

None. Tool returns whatever the external API reports. API failures bubble up (fail fast per Constitution).

## Error Conditions

**Fail Fast** (per Constitution Principle V):
- If API key missing (`OPENWEATHER_API_KEY` not set) → `KeyError` or custom error bubbles up
- If GeocodingTool fails (invalid location) → exception from GeocodingTool bubbles up
- If OpenWeatherMap API fails (network error, invalid response) → `HTTPError` or `URLError` bubbles up
- If API returns error (invalid coordinates, rate limit) → API error bubbles up
- If JSON parsing fails → `json.JSONDecodeError` bubbles up
- No try/except blocks, no error recovery

## Performance Characteristics

- **Execution Time**: 1-3 seconds (dominated by API latency)
  - Geocoding call: ~500ms (if location specified)
  - OpenWeatherMap API: ~500ms - 1.5s
  - JSON parsing: <10ms
  - Temperature/wind conversion: <1ms
- **Memory**: ~5-10KB per response (JSON payload from API)
- **CPU**: Negligible (network I/O bound)
- **Meets Requirement**: SC-004 (<3 seconds for weather lookups) ✓

## Sample Output

### Current Weather Only (User Story 1)

**Paris, France**:
```python
{
    "temperature_celsius": 15.5,
    "temperature_fahrenheit": 59.9,
    "feels_like_celsius": 14.2,
    "feels_like_fahrenheit": 57.6,
    "conditions": "Scattered Clouds",
    "humidity": 65,
    "wind_speed_kph": 19.8,
    "wind_speed_mph": 12.3,
    "location_name": "Paris, France",
    "coordinates": {"latitude": 48.8588, "longitude": 2.3200}
}
```

**Tokyo, Japan**:
```python
{
    "temperature_celsius": 22.0,
    "temperature_fahrenheit": 71.6,
    "feels_like_celsius": 21.5,
    "feels_like_fahrenheit": 70.7,
    "conditions": "Clear Sky",
    "humidity": 55,
    "wind_speed_kph": 14.4,
    "wind_speed_mph": 8.9,
    "location_name": "Tokyo, Japan",
    "coordinates": {"latitude": 35.6821, "longitude": 139.7622}
}
```

### Current Weather + Forecast (User Story 2)

**New York, USA**:
```python
{
    "temperature_celsius": 10.5,
    "temperature_fahrenheit": 50.9,
    "feels_like_celsius": 8.2,
    "feels_like_fahrenheit": 46.8,
    "conditions": "Light Rain",
    "humidity": 75,
    "wind_speed_kph": 25.2,
    "wind_speed_mph": 15.7,
    "location_name": "New York, United States",
    "coordinates": {"latitude": 40.7128, "longitude": -74.0060},
    "forecast_days": [
        {
            "date": "2026-02-14",
            "high_temp_celsius": 12.0,
            "high_temp_fahrenheit": 53.6,
            "low_temp_celsius": 8.0,
            "low_temp_fahrenheit": 46.4,
            "conditions": "Cloudy",
            "humidity": 70,
            "wind_speed_kph": 20.0,
            "wind_speed_mph": 12.4
        },
        {
            "date": "2026-02-15",
            "high_temp_celsius": 15.0,
            "high_temp_fahrenheit": 59.0,
            "low_temp_celsius": 10.0,
            "low_temp_fahrenheit": 50.0,
            "conditions": "Partly Cloudy",
            "humidity": 60,
            "wind_speed_kph": 18.0,
            "wind_speed_mph": 11.2
        },
        {
            "date": "2026-02-16",
            "high_temp_celsius": 18.0,
            "high_temp_fahrenheit": 64.4,
            "low_temp_celsius": 12.0,
            "low_temp_fahrenheit": 53.6,
            "conditions": "Clear Sky",
            "humidity": 50,
            "wind_speed_kph": 15.0,
            "wind_speed_mph": 9.3
        },
        {
            "date": "2026-02-17",
            "high_temp_celsius": 20.0,
            "high_temp_fahrenheit": 68.0,
            "low_temp_celsius": 14.0,
            "low_temp_fahrenheit": 57.2,
            "conditions": "Sunny",
            "humidity": 45,
            "wind_speed_kph": 12.0,
            "wind_speed_mph": 7.5
        },
        {
            "date": "2026-02-18",
            "high_temp_celsius": 22.0,
            "high_temp_fahrenheit": 71.6,
            "low_temp_celsius": 16.0,
            "low_temp_fahrenheit": 60.8,
            "conditions": "Clear Sky",
            "humidity": 40,
            "wind_speed_kph": 10.0,
            "wind_speed_mph": 6.2
        }
    ]
}
```

All outputs follow the same structure with consistent key names.

## Data Structure Type Hints

```python
from typing import Optional, Any

# Return type:
dict[str, Any]  # Keys are strings, values vary (float for temps, int for humidity, str for conditions, etc.)

# Method annotation:
def execute(self, location: Optional[str] = None, include_forecast: bool = False) -> dict[str, Any]:
    ...
```

## JSON Serialization

The dictionary is JSON-serializable without any custom encoding:
```python
import json

weather_info = tool.execute("Paris", include_forecast=True)
json_string = json.dumps(weather_info, indent=2)
# Agent can parse this easily
```

## Implementation Skeleton

```python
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
        """Initialize weather tool with geocoding tool."""
        self.geocoding_tool = GeocodingTool()
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENWEATHER_API_KEY environment variable not set")

    def execute(self, location: Optional[str] = None, include_forecast: bool = False) -> dict[str, Any]:
        """Returns weather information for a location or current location."""
        # Get coordinates via geocoding tool
        geo_data = self.geocoding_tool.execute(location)
        lat = geo_data["latitude"]
        lon = geo_data["longitude"]
        location_name = f"{geo_data.get('city', 'Unknown')}, {geo_data['country']}"

        # Fetch weather data
        weather_data = self._fetch_weather(lat, lon)

        # Parse response
        result = self._parse_current_weather(weather_data, location_name, lat, lon)

        # Add forecast if requested
        if include_forecast:
            result["forecast_days"] = self._parse_forecast(weather_data)

        return result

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
    def _celsius_to_fahrenheit(celsius: float) -> float:
        """Convert Celsius to Fahrenheit."""
        return (celsius * 9/5) + 32

    @staticmethod
    def _timestamp_to_date(timestamp: int) -> str:
        """Convert Unix timestamp to ISO date string."""
        from datetime import datetime, timezone
        return datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime('%Y-%m-%d')
```
