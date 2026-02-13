"""Geocoding tool for converting location names to coordinates."""

import json
import urllib.request
from typing import Any, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import quote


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
        if location is None:
            return self._get_current_location()
        else:
            return self._geocode_location(location)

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

    def _geocode_location(self, location: str) -> dict[str, Any]:
        """Geocode a location name to coordinates using Nominatim API.

        Args:
            location: Location string (city, place, address, zip code)

        Returns:
            Standardized dictionary with geographic information
        """
        # URL encode location parameter
        encoded_location = quote(location)

        # Construct Nominatim API URL
        url = f"https://nominatim.openstreetmap.org/search?q={encoded_location}&format=json&limit=1"

        # Fetch and parse response
        data = self._fetch_json(url)
        return self._parse_nominatim_response(data)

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

    def _get_current_location(self) -> dict[str, Any]:
        """Get current location via IP geolocation using ip-api.com.

        Returns:
            Standardized dictionary with geographic information
        """
        url = "http://ip-api.com/json/"
        data = self._fetch_json(url)
        return self._parse_ip_api_response(data)

    def _parse_ip_api_response(self, data: dict) -> dict[str, Any]:
        """Parse ip-api.com response to standard format.

        Args:
            data: Dictionary response from ip-api.com

        Returns:
            Standardized dictionary with geographic information
        """
        if data.get('status') != 'success':
            raise ValueError(f"IP geolocation failed: {data.get('message', 'Unknown error')}")

        city = data.get('city')
        region_name = data.get('regionName')
        country = data.get('country')

        return {
            'latitude': data['lat'],
            'longitude': data['lon'],
            'city': city,
            'region': region_name,
            'country': country,
            'country_code': data.get('countryCode', '').lower(),
            'timezone': data.get('timezone'),
            'formatted_address': f"{city}, {region_name}, {country}" if city and region_name and country else None
        }
