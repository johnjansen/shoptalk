# Quickstart: Geocoding Tool

**Feature**: 005-user-location-tool
**Date**: 2026-02-13

## Overview

The Geocoding Tool provides geographic coordinate information for the ShopTalk agent. It supports two primary use cases:
1. **Forward Geocoding** (P1 MVP): Convert location names to coordinates ("Where is Paris?")
2. **Current Location Detection** (P2): Detect user's current location via IP geolocation ("Where am I?")

This tool is designed to be used by other tools (like weather tool) that need coordinates.

## Basic Usage

### Agent Interaction

**User asks about a location (Forward Geocoding):**
```text
User: Where is Paris?
Agent: [calls GeocodingTool.execute("Paris")]
      Paris is located at 48.86°N, 2.32°E in France.

User: What are the coordinates for Tokyo?
Agent: [calls GeocodingTool.execute("Tokyo")]
      Tokyo is at 35.68°N, 139.76°E in Japan.

User: Where is the Eiffel Tower?
Agent: [calls GeocodingTool.execute("Eiffel Tower")]
      The Eiffel Tower is at 48.858°N, 2.294°E in Paris, France.

User: What's the location of 10001?
Agent: [calls GeocodingTool.execute("10001")]
      10001 (New York) is at 40.75°N, 73.99°W in the United States.
```

**User asks about current location:**
```text
User: Where am I?
Agent: [calls GeocodingTool.execute()]
      You are in San Francisco, California, United States (37.77°N, 122.42°W).

User: What's my current location?
Agent: [calls GeocodingTool.execute(None)]
      Your current location is San Francisco, California, United States.

User: Where am I right now?
Agent: [calls GeocodingTool.execute()]
      You are currently in San Francisco, California, United States (37.77°N, 122.42°W).
```

### Direct Tool Call

```python
from src.tools.geocoding_tool import GeocodingTool

# Create tool instance
tool = GeocodingTool()

# Forward geocoding: location name → coordinates
location_info = tool.execute("Paris")
print(location_info)
# Output:
# {
#     'latitude': 48.8588897,
#     'longitude': 2.3200410217200766,
#     'city': 'Paris',
#     'region': 'Île-de-France',
#     'country': 'France',
#     'country_code': 'fr',
#     'timezone': None,
#     'formatted_address': 'Paris, Île-de-France, France métropolitaine, France'
# }

# Current location: no parameter → IP geolocation
current_location = tool.execute()
print(current_location)
# Output:
# {
#     'latitude': 37.7749,
#     'longitude': -122.4194,
#     'city': 'San Francisco',
#     'region': 'California',
#     'country': 'United States',
#     'country_code': 'US',
#     'timezone': 'America/Los_Angeles',
#     'formatted_address': 'San Francisco, California, United States'
# }
```

## Integration with Agent

### Tool Registration

```python
# In src/services/agent_service.py or wherever tools are registered

from src.tools.geocoding_tool import GeocodingTool

class AgentService:
    def __init__(self):
        self.tools = {
            'datetime': DateTimeTool(),
            'user_info': UserInfoTool(),
            'geocoding': GeocodingTool(),
            # other tools...
        }

    def execute_tool(self, tool_name: str, **kwargs):
        if tool_name == 'geocoding':
            location = kwargs.get('location', None)
            return self.tools['geocoding'].execute(location)
```

### Agent Decision Flow

**Forward Geocoding Flow:**
```text
1. User: "Where is Paris?"
2. Agent analyzes query → identifies location lookup intent
3. Agent extracts location name: "Paris"
4. Agent calls geocoding tool with location parameter
5. Tool returns: {"latitude": 48.858, "longitude": 2.320, "city": "Paris", "country": "France", ...}
6. Agent parses dictionary
7. Agent formats human-readable response
8. Agent responds: "Paris is located at 48.86°N, 2.32°E in France."
```

**Current Location Flow:**
```text
1. User: "Where am I?"
2. Agent analyzes query → identifies current location intent
3. Agent calls geocoding tool without parameters (or None)
4. Tool returns: {"latitude": 37.7749, "longitude": -122.4194, "city": "San Francisco", ...}
5. Agent parses dictionary
6. Agent formats human-readable response
7. Agent responds: "You are in San Francisco, California, United States."
```

## Output Format

### Dictionary Structure

```python
{
    "latitude": float,           # Geographic latitude coordinate (required)
    "longitude": float,          # Geographic longitude coordinate (required)
    "city": str,                # City name (may be None)
    "region": str,              # State/province/region name (may be None)
    "country": str,             # Country name (required)
    "country_code": str,        # ISO 3166-1 alpha-2 country code (required)
    "timezone": str,            # IANA timezone identifier (may be None for geocoded locations)
    "formatted_address": str    # Human-readable address string (may be None)
}
```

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

**London, UK**:
```python
{
    "latitude": 51.5073219,
    "longitude": -0.1276474,
    "city": "London",
    "region": "England",
    "country": "United Kingdom",
    "country_code": "gb",
    "timezone": None,
    "formatted_address": "London, England, United Kingdom"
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

**Sydney, Australia**:
```python
{
    "latitude": -33.8688,
    "longitude": 151.2093,
    "city": "Sydney",
    "region": "New South Wales",
    "country": "Australia",
    "country_code": "AU",
    "timezone": "Australia/Sydney",
    "formatted_address": "Sydney, New South Wales, Australia"
}
```

## Parsing the Output

### Extract Specific Fields

```python
location_info = tool.execute("Paris")

# Access individual fields
latitude = location_info["latitude"]
longitude = location_info["longitude"]
city = location_info["city"]
country = location_info["country"]
timezone = location_info["timezone"]  # May be None for geocoded locations

# Format for display
print(f"Location: {city}, {country}")
print(f"Coordinates: {latitude:.4f}°N, {longitude:.4f}°E")
if timezone:
    print(f"Timezone: {timezone}")
```

### Convert to JSON

```python
import json

location_info = tool.execute("Tokyo")
json_string = json.dumps(location_info, indent=2)
print(json_string)
```

### Agent Formatting Examples

```python
# Concise summary
summary = f"{info['city']}, {info['country']} ({info['latitude']:.2f}°N, {info['longitude']:.2f}°E)"
# Output: "Paris, France (48.86°N, 2.32°E)"

# Detailed view
details = f"""
Location: {info['city']}, {info['region']}, {info['country']}
Coordinates: {info['latitude']:.4f}°N, {info['longitude']:.4f}°E
Country Code: {info['country_code'].upper()}
Timezone: {info['timezone'] or 'Unknown'}
"""

# Use for other tools (e.g., weather tool)
coords = (info['latitude'], info['longitude'])
weather_data = weather_tool.execute(*coords)
```

## Common Scenarios

### Scenario 1: City Lookup

```text
User: Where is Paris?
Tool Output: {"latitude": 48.858, "longitude": 2.320, "city": "Paris", "country": "France", ...}
Agent Response: "Paris is located at 48.86°N, 2.32°E in France."
```

### Scenario 2: Landmark Lookup

```text
User: Where is the Eiffel Tower?
Tool Output: {"latitude": 48.858, "longitude": 2.294, "city": "Paris", "country": "France", ...}
Agent Response: "The Eiffel Tower is located at 48.86°N, 2.29°E in Paris, France."
```

### Scenario 3: Zip Code Lookup

```text
User: What's the location of 10001?
Tool Output: {"latitude": 40.750, "longitude": -73.997, "city": "New York", "country": "United States", ...}
Agent Response: "10001 is located at 40.75°N, 73.99°W in New York, United States."
```

### Scenario 4: Current Location

```text
User: Where am I?
Tool Output: {"latitude": 37.7749, "longitude": -122.4194, "city": "San Francisco", "timezone": "America/Los_Angeles", ...}
Agent Response: "You are in San Francisco, California, United States (37.77°N, 122.42°W) in the America/Los_Angeles timezone."
```

### Scenario 5: Address Lookup

```text
User: Where is 1600 Pennsylvania Avenue?
Tool Output: {"latitude": 38.897, "longitude": -77.036, "city": "Washington", "country": "United States", ...}
Agent Response: "1600 Pennsylvania Avenue is located at 38.90°N, 77.04°W in Washington, United States."
```

### Scenario 6: Integration with Weather Tool

```text
User: What's the weather in Tokyo?
Agent: [calls GeocodingTool.execute("Tokyo")]
      [extracts coordinates: 35.68°N, 139.76°E]
      [calls WeatherTool.execute(35.68, 139.76)]
      The weather in Tokyo (35.68°N, 139.76°E) is currently 22°C and partly cloudy.
```

## Use by Other Tools

The geocoding tool is designed to be used by other tools that need coordinates:

```python
# Example: Weather tool using geocoding tool
class WeatherTool:
    def __init__(self):
        self.geocoding_tool = GeocodingTool()

    def execute(self, location: str = None):
        # Get coordinates for location
        if location:
            geo_info = self.geocoding_tool.execute(location)
        else:
            geo_info = self.geocoding_tool.execute()  # Current location

        lat = geo_info["latitude"]
        lon = geo_info["longitude"]

        # Use coordinates for weather API
        weather_data = self._fetch_weather(lat, lon)
        return weather_data
```

## Performance

- **Execution Time**: 500ms - 2 seconds per call (API latency)
  - Forward geocoding (Nominatim): ~500ms - 1.5 seconds
  - Current location (ip-api): ~100ms - 500ms
- **Memory**: ~2-5KB per response (JSON payload)
- **Rate Limits**:
  - Nominatim: 1 request/second (guideline, not enforced)
  - ip-api.com: 45 requests/minute (free tier)
- **Caching**: None (always fresh data)
- **Thread Safety**: Yes (stateless, no shared state)

## Validation

### Manual Testing

```bash
# Run ShopTalk
uvx --from git+https://github.com/johnjansen/shoptalk shoptalk

# Ask geocoding questions
> Where is Paris?
> Where is Tokyo?
> What are the coordinates for London?
> Where is the Eiffel Tower?
> Where am I?
> What's my current location?
```

### Verify Output Accuracy

```python
# Test forward geocoding
location_info = tool.execute("Paris")
assert location_info["city"] == "Paris"
assert location_info["country"] == "France"
assert location_info["country_code"] == "fr"
assert 48.8 < location_info["latitude"] < 48.9  # Approximate Paris latitude
assert 2.2 < location_info["longitude"] < 2.4   # Approximate Paris longitude

# Test current location
current_info = tool.execute()
assert current_info["latitude"] is not None
assert current_info["longitude"] is not None
assert current_info["country"] is not None
assert current_info["timezone"] is not None  # IP geolocation includes timezone
```

### Compare with External Services

```bash
# Verify coordinates match Google Maps or OpenStreetMap
# Example: Paris should be ~48.86°N, 2.32°E
# Example: Tokyo should be ~35.68°N, 139.76°E
# Example: New York should be ~40.71°N, 74.01°W
```

## Troubleshooting

### Issue: Location not found

**Cause**: Misspelled location name or obscure place
**Expected Behavior**: Nominatim returns empty list `[]`, tool will fail
**Solution**: This is correct behavior per spec (fail fast)

### Issue: Network error or timeout

**Cause**: API unreachable or slow response
**Expected Behavior**: `HTTPError` or `URLError` bubbles up
**Solution**: Retry request or check network connection

### Issue: Rate limit exceeded

**Cause**: Too many requests in short time
**Expected Behavior**: API may return error or throttle response
**Solution**: Reduce request frequency (Nominatim: max 1 req/sec, ip-api: max 45 req/min)

### Issue: Timezone missing for geocoded locations

**Cause**: Nominatim API doesn't return timezone information
**Expected Behavior**: `timezone` field is `None` for forward geocoding
**Solution**: This is acceptable per spec; timezone only guaranteed for IP geolocation

### Issue: IP geolocation inaccurate

**Cause**: IP address doesn't accurately reflect physical location (VPN, proxy, data center IPs)
**Expected Behavior**: Tool returns whatever ip-api.com reports
**Solution**: User should be aware that IP geolocation is city-level accuracy at best

### Issue: Tool fails with exception

**Expected Behavior**: Fail fast (Constitution Principle V)
**Solution**: Check network connectivity, API availability, and input format

## Next Steps

After implementing the geocoding tool:

1. Register tool with agent service
2. Test with manual queries (both forward geocoding and current location)
3. Verify API responses match expected format
4. Confirm cross-platform compatibility
5. Check performance (<2 seconds per call)
6. Integrate with other tools (e.g., weather tool) that need coordinates

See `tasks.md` for detailed implementation tasks.

## API References

### Nominatim (OpenStreetMap)

- **Documentation**: https://nominatim.org/release-docs/latest/api/Search/
- **API URL**: `https://nominatim.openstreetmap.org/search?q={location}&format=json&limit=1`
- **User-Agent Required**: Yes (e.g., "ShopTalk/1.0")
- **Rate Limit**: 1 request/second (guideline)
- **Response Format**: JSON array of results

### ip-api.com

- **Documentation**: https://ip-api.com/docs/api:json
- **API URL**: `http://ip-api.com/json/`
- **API Key Required**: No (free tier)
- **Rate Limit**: 45 requests/minute (free tier)
- **Response Format**: JSON object
