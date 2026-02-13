"""Weather tool for retrieving current conditions and forecasts."""

import json
import os
import urllib.request
from datetime import datetime, timezone
from typing import Any, Optional
from urllib.error import HTTPError, URLError

from src.tools.geocoding_tool import GeocodingTool


class WeatherTool:
    """Tool that provides weather information for locations."""

    def __init__(self):
        """Initialize weather tool with geocoding tool and API key."""
        self.geocoding_tool = GeocodingTool()
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENWEATHER_API_KEY environment variable not set")

    def execute(self, location: Optional[str] = None, include_forecast: bool = False) -> dict[str, Any]:
        """Returns weather information for a location or current location.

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
                - conditions: str - Weather description
                - humidity: int - Humidity percentage (0-100)
                - wind_speed_kph: float - Wind speed in km/h
                - wind_speed_mph: float - Wind speed in mph
                - location_name: str - Location name
                - coordinates: dict - {"latitude": float, "longitude": float}

                **Forecast (only if include_forecast=True)**:
                - forecast_days: list[dict] - Array of 5 daily forecasts

        Example:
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
        """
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
        """Fetch weather data from OpenWeatherMap API.

        Args:
            lat: Latitude coordinate
            lon: Longitude coordinate

        Returns:
            dict[str, Any]: Raw API response with current weather and daily forecast
        """
        url = (
            f"https://api.openweathermap.org/data/3.0/onecall?"
            f"lat={lat}&lon={lon}&appid={self.api_key}&units=metric"
            f"&exclude=minutely,hourly,alerts"
        )
        request = urllib.request.Request(url, headers={'User-Agent': 'ShopTalk/1.0'})
        with urllib.request.urlopen(request, timeout=5) as response:
            return json.loads(response.read().decode('utf-8'))

    def _parse_current_weather(self, data: dict, location_name: str, lat: float, lon: float) -> dict[str, Any]:
        """Parse current weather from API response.

        Args:
            data: Raw API response
            location_name: Formatted location name
            lat: Latitude coordinate
            lon: Longitude coordinate

        Returns:
            dict[str, Any]: Parsed current weather data
        """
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
        """Parse 5-day forecast from API response.

        Args:
            data: Raw API response

        Returns:
            list[dict[str, Any]]: Array of 5 daily forecasts
        """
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
        """Convert Celsius to Fahrenheit.

        Args:
            celsius: Temperature in Celsius

        Returns:
            float: Temperature in Fahrenheit
        """
        return (celsius * 9/5) + 32

    @staticmethod
    def _timestamp_to_date(timestamp: int) -> str:
        """Convert Unix timestamp to ISO date string.

        Args:
            timestamp: Unix timestamp

        Returns:
            str: ISO date string (YYYY-MM-DD)
        """
        return datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime('%Y-%m-%d')
