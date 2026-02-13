# Quickstart: Weather Tool

**Feature**: 006-weather-tool
**Date**: 2026-02-13

## Overview

The Weather Tool provides current weather conditions and forecasts for the ShopTalk agent. It supports two primary use cases:
1. **Current Weather Retrieval** (P1 MVP): Get current weather for any location or auto-detect current location
2. **Weather Forecast Retrieval** (P2): Get 5-day forecast with daily high/low temperatures

This tool integrates with the Geocoding Tool (feature 005) for location resolution.

## Basic Usage

### Agent Interaction

**User asks about current weather:**
```text
User: What's the weather?
Agent: [calls GeocodingTool.execute() for current location]
      [calls WeatherTool.execute() with coordinates]
      The weather in San Francisco is 18°C (64°F), Partly Cloudy, 65% humidity, 15 km/h wind.

User: What's the weather in Tokyo?
Agent: [calls GeocodingTool.execute("Tokyo") for coordinates]
      [calls WeatherTool.execute() with Tokyo coordinates]
      The weather in Tokyo is 22°C (72°F), Clear Sky, 55% humidity, 12 km/h wind.

User: Is it raining in London?
Agent: [calls WeatherTool.execute() for London]
      No, it's not raining in London. Current conditions: Cloudy, 12°C (54°F).
```

**User asks about forecast:**
```text
User: What's the forecast?
Agent: [calls WeatherTool.execute(include_forecast=True) with current location]
      5-day forecast for San Francisco:
      - Tomorrow: 20/15°C (68/59°F), Sunny
      - Friday: 22/16°C (72/61°F), Partly Cloudy
      - Saturday: 19/14°C (66/57°F), Cloudy
      ...

User: What's the weather forecast for Paris?
Agent: [calls WeatherTool.execute("Paris", include_forecast=True)]
      5-day forecast for Paris:
      - Tomorrow: 16/10°C (61/50°F), Light Rain
      - Friday: 18/12°C (64/54°F), Partly Cloudy
      ...
```

### Direct Tool Call

```python
from src.tools.weather_tool import WeatherTool

# Create tool instance
tool = WeatherTool()

# Current weather for specified location
weather = tool.execute("Paris")
print(weather)
# Output:
# {
#     'temperature_celsius': 15.5,
#     'temperature_fahrenheit': 59.9,
#     'feels_like_celsius': 14.2,
#     'feels_like_fahrenheit': 57.6,
#     'conditions': 'Scattered Clouds',
#     'humidity': 65,
#     'wind_speed_kph': 19.8,
#     'wind_speed_mph': 12.3,
#     'location_name': 'Paris, France',
#     'coordinates': {'latitude': 48.8588, 'longitude': 2.3200}
# }

# Current weather for current location
current_weather = tool.execute()
print(current_weather)

# Weather + 5-day forecast
forecast_data = tool.execute("Tokyo", include_forecast=True)
print(forecast_data)
# Output includes 'forecast_days' array with 5 days
```

## Setup Requirements

### API Key Configuration

Before using the weather tool, you must set the OpenWeatherMap API key:

```bash
# Set environment variable (Linux/macOS)
export OPENWEATHER_API_KEY="your_api_key_here"

# Set environment variable (Windows PowerShell)
$env:OPENWEATHER_API_KEY="your_api_key_here"

# Or add to ~/.bashrc or ~/.zshrc for persistence
echo 'export OPENWEATHER_API_KEY="your_api_key_here"' >> ~/.bashrc
```

**Get API Key**:
1. Sign up at https://openweathermap.org/api
2. Navigate to API Keys section
3. Copy your API key
4. Free tier: 1000 calls/day (sufficient for prototype)

### Validation

```python
import os
print(os.getenv("OPENWEATHER_API_KEY"))  # Should print your API key
```

If not set, WeatherTool will raise `ValueError` on instantiation (fail fast per Constitution).

## Output Format

### Current Weather Structure

```python
{
    "temperature_celsius": float,       # Current temperature in Celsius
    "temperature_fahrenheit": float,    # Current temperature in Fahrenheit
    "feels_like_celsius": float,        # "Feels like" temperature in Celsius
    "feels_like_fahrenheit": float,     # "Feels like" temperature in Fahrenheit
    "conditions": str,                  # Weather description (e.g., "Partly Cloudy")
    "humidity": int,                    # Humidity percentage (0-100)
    "wind_speed_kph": float,           # Wind speed in km/h
    "wind_speed_mph": float,           # Wind speed in mph
    "location_name": str,              # Location name (e.g., "Paris, France")
    "coordinates": {                    # Geographic coordinates
        "latitude": float,
        "longitude": float
    }
}
```

### Forecast Structure (when include_forecast=True)

```python
{
    ... (current weather fields above),
    "forecast_days": [                  # Array of 5 daily forecasts
        {
            "date": str,                # ISO date (YYYY-MM-DD)
            "high_temp_celsius": float,  # Daily high in Celsius
            "high_temp_fahrenheit": float, # Daily high in Fahrenheit
            "low_temp_celsius": float,   # Daily low in Celsius
            "low_temp_fahrenheit": float, # Daily low in Fahrenheit
            "conditions": str,           # Weather description
            "humidity": int,             # Average humidity percentage
            "wind_speed_kph": float,    # Wind speed in km/h
            "wind_speed_mph": float     # Wind speed in mph
        },
        ... (4 more days)
    ]
}
```

## Common Scenarios

### Scenario 1: Current Weather for Specified Location

```text
User: What's the weather in Paris?
Tool Output: {"temperature_celsius": 15.5, "conditions": "Scattered Clouds", ...}
Agent Response: "The weather in Paris is 15.5°C (59.9°F), Scattered Clouds, 65% humidity."
```

### Scenario 2: Current Weather for Current Location

```text
User: What's the weather?
Tool Output: {"temperature_celsius": 18.5, "location_name": "San Francisco, United States", ...}
Agent Response: "The weather in San Francisco is 18.5°C (65.3°F), Partly Cloudy."
```

### Scenario 3: Check if Raining

```text
User: Is it raining in London?
Tool Output: {"conditions": "Cloudy", ...}
Agent Response: "No, it's not raining in London. Current conditions: Cloudy, 12°C."
```

### Scenario 4: Temperature Query

```text
User: What's the temperature in New York?
Tool Output: {"temperature_celsius": 10.5, "temperature_fahrenheit": 50.9, ...}
Agent Response: "The temperature in New York is 10.5°C (50.9°F)."
```

### Scenario 5: Weather Forecast

```text
User: What's the forecast for this week?
Tool Output: {"temperature_celsius": 18.5, "forecast_days": [...5 days...]}
Agent Response: "5-day forecast: Tomorrow 20/15°C (Sunny), Friday 22/16°C (Partly Cloudy), ..."
```

## Performance

- **Execution Time**: 1-3 seconds per call (API latency)
  - Geocoding: ~500ms (if location specified)
  - OpenWeatherMap API: ~500ms - 1.5s
- **Memory**: ~5-10KB per response (JSON payload)
- **API Rate Limits**: Free tier: 1000 calls/day, 60 calls/minute
- **Caching**: None (always fresh data)
- **Thread Safety**: Yes (stateless, no shared state except geocoding tool)

## Troubleshooting

### Issue: ValueError on initialization

**Cause**: `OPENWEATHER_API_KEY` environment variable not set
**Solution**: Set the environment variable (see Setup Requirements above)

### Issue: HTTPError 401 Unauthorized

**Cause**: Invalid or expired API key
**Solution**: Verify API key is correct, sign up for new key if needed

### Issue: HTTPError 429 Too Many Requests

**Cause**: Rate limit exceeded (1000 calls/day on free tier)
**Solution**: Wait until rate limit resets (usually 24 hours) or upgrade plan

### Issue: Location not found

**Cause**: GeocodingTool cannot find the specified location
**Expected Behavior**: Error bubbles up from GeocodingTool (fail fast)
**Solution**: Try more specific location name (e.g., "Springfield, Illinois" instead of "Springfield")

### Issue: Network timeout

**Cause**: API unreachable or slow response
**Expected Behavior**: `URLError` bubbles up after 5-second timeout
**Solution**: Check internet connection, retry request

## Next Steps

After implementing the weather tool:

1. Set up OpenWeatherMap API key in environment
2. Register tool with agent service
3. Test with manual queries (current weather and forecast)
4. Verify integration with geocoding tool (feature 005)
5. Verify temperature conversions (C ↔ F)
6. Check performance (<3 seconds per call)

See `tasks.md` for detailed implementation tasks.
