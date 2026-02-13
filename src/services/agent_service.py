"""Agent service for orchestrating pydantic-ai agent interactions."""
from typing import Optional
import re
from src.models.conversation import Conversation
from src.models.message import Message, MessageRole, ToolCall
from src.services.ollama_client import OllamaClient
from src.tools.file_tool import read_file, write_file
from src.tools.datetime_tool import DateTimeTool
from src.tools.user_info_tool import UserInfoTool
from src.tools.geocoding_tool import GeocodingTool
from src.tools.weather_tool import WeatherTool


class AgentService:
    """Service for managing agent interactions and conversation flow."""

    def __init__(
        self,
        model_name: str = "llama2",
        temperature: float = 0.7,
        max_tokens: int = 1000
    ):
        """Initialize agent service.

        Args:
            model_name: Ollama model to use
            temperature: LLM sampling temperature
            max_tokens: Maximum tokens to generate
        """
        self.ollama_client = OllamaClient(model_name=model_name, temperature=temperature)
        self.max_tokens = max_tokens
        self.tools_enabled = True
        self.system_prompt = (
            "You are a helpful AI assistant with access to file operation tools, datetime information, user information, geocoding services, and weather information. "
            "Provide clear, concise, and accurate responses. "
            "Remember the conversation context and refer back to previous messages when relevant. "
            "\n\nAvailable tools:"
            "\n- read_file(path): Read contents of a file"
            "\n- write_file(path, content): Write content to a file"
            "\n- datetime_tool(): Get current date and time in ISO8601 format"
            "\n- user_info_tool(): Get system user information (username, home directory, OS, hostname, current directory)"
            "\n- geocoding_tool(location): Get geographic coordinates and information for any location (or current location if no parameter)"
            "\n- weather_tool(location, include_forecast): Get current weather and optional 5-day forecast for any location (or current location if no parameter)"
            "\n\nWhen the user asks you to read or write files, asks for the current time, asks about user/system info, asks about locations, or asks about weather, "
            "acknowledge the request and mention that you'll use the appropriate tool. The tool will be executed automatically."
        )

    def send_message(
        self,
        user_message: str,
        conversation: Conversation
    ) -> Message:
        """Send a user message and get agent response with conversation context.

        Args:
            user_message: The user's message text
            conversation: Current conversation for context

        Returns:
            Message object containing the agent's response
        """
        # Detect if user is asking for file operations
        tool_calls = []
        tool_results = []

        if self.tools_enabled:
            # Simple pattern matching for tool detection (prototype approach)
            # Read file pattern: "read <filename>" or "read the file <filename>"
            read_match = re.search(r'read\s+(?:the\s+)?(?:file\s+)?["\']?([^\s"\']+)["\']?', user_message, re.IGNORECASE)
            if read_match:
                file_path = read_match.group(1)
                result = read_file(file_path)
                tool_calls.append(ToolCall(
                    tool_name="read_file",
                    parameters={"path": file_path},
                    result=result.content if result.success else result.error,
                    success=result.success,
                    error=result.error
                ))
                tool_results.append(f"File read result: {result.content if result.success else result.error}")

            # Write file pattern: "create/write <filename> with <content>"
            write_match = re.search(
                r'(?:create|write)\s+(?:a\s+)?(?:file\s+)?["\']?([^\s"\']+)["\']?\s+(?:with|containing)\s+["\'](.+?)["\']',
                user_message,
                re.IGNORECASE
            )
            if write_match:
                file_path = write_match.group(1)
                content = write_match.group(2)
                result = write_file(file_path, content)
                tool_calls.append(ToolCall(
                    tool_name="write_file",
                    parameters={"path": file_path, "content": content},
                    result=f"Wrote {result.bytes_written} bytes" if result.success else result.error,
                    success=result.success,
                    error=result.error
                ))
                tool_results.append(f"File write result: {'Success' if result.success else result.error}")

            # DateTime pattern: "what time is it?", "what's the date?", "current time", etc.
            datetime_patterns = [
                r'what\s+(?:is\s+)?(?:the\s+)?(?:current\s+)?time',
                r'what\s+(?:is\s+)?(?:the\s+)?date',
                r'what\s+(?:is\s+)?today',
                r'current\s+(?:date|time)',
                r'tell\s+me\s+the\s+(?:date|time)',
            ]
            datetime_match = any(re.search(pattern, user_message, re.IGNORECASE) for pattern in datetime_patterns)
            if datetime_match:
                datetime_tool = DateTimeTool()
                timestamp = datetime_tool.execute()
                tool_calls.append(ToolCall(
                    tool_name="datetime_tool",
                    parameters={},
                    result=timestamp,
                    success=True,
                    error=None
                ))
                tool_results.append(f"Current datetime (ISO8601): {timestamp}")

            # User Info pattern: "who am i?", "what's my username?", "my home directory", etc.
            userinfo_patterns = [
                r'who\s+am\s+i',
                r'what\s+(?:is\s+)?my\s+username',
                r'what\s+(?:is\s+)?my\s+home\s+directory',
                r'what\s+operating\s+system',
                r'what\s+os\s+am\s+i\s+(?:using|on)',
                r'what\s+(?:is\s+)?my\s+hostname',
                r'what\s+(?:is\s+)?my\s+current\s+directory',
                r'system\s+(?:information|info)',
                r'user\s+(?:information|info)',
            ]
            userinfo_match = any(re.search(pattern, user_message, re.IGNORECASE) for pattern in userinfo_patterns)
            if userinfo_match:
                user_info_tool = UserInfoTool()
                user_info = user_info_tool.execute()
                import json
                user_info_str = json.dumps(user_info, indent=2)
                tool_calls.append(ToolCall(
                    tool_name="user_info_tool",
                    parameters={},
                    result=user_info_str,
                    success=True,
                    error=None
                ))
                tool_results.append(f"User info: {user_info_str}")

            # Geocoding pattern: "where is X?", "what are coordinates for X?", "where am i?", etc.
            # Extract location from query
            location_to_geocode = None
            geocoding_patterns = [
                r'where\s+is\s+([^?]+)',  # "where is Paris?"
                r'what\s+(?:are\s+)?(?:the\s+)?coordinates\s+(?:for|of)\s+([^?]+)',  # "what are coordinates for Tokyo?"
                r'what\s+timezone\s+is\s+([^?]+)\s+in',  # "what timezone is London in?"
                r'locate\s+([^?]+)',  # "locate New York"
            ]
            for pattern in geocoding_patterns:
                match = re.search(pattern, user_message, re.IGNORECASE)
                if match:
                    location_to_geocode = match.group(1).strip()
                    break

            # Current location pattern: "where am i?", "what's my location?", "my current location", etc.
            current_location_patterns = [
                r'where\s+am\s+i',
                r'what\s+(?:is\s+)?my\s+(?:current\s+)?location',
                r'what\s+(?:is\s+)?my\s+(?:current\s+)?timezone',
                r'current\s+location',
            ]
            is_current_location_query = any(re.search(pattern, user_message, re.IGNORECASE) for pattern in current_location_patterns)

            if location_to_geocode or is_current_location_query:
                geocoding_tool = GeocodingTool()
                if is_current_location_query:
                    # Call without location parameter to get current location
                    geo_data = geocoding_tool.execute()
                else:
                    # Call with location parameter for forward geocoding
                    geo_data = geocoding_tool.execute(location_to_geocode)

                import json
                geo_data_str = json.dumps(geo_data, indent=2)
                tool_calls.append(ToolCall(
                    tool_name="geocoding_tool",
                    parameters={"location": location_to_geocode if location_to_geocode else None},
                    result=geo_data_str,
                    success=True,
                    error=None
                ))

                # Format location info for display
                location_name = geo_data.get('formatted_address') or f"{geo_data.get('city', 'Unknown')}, {geo_data.get('country', 'Unknown')}"
                lat = geo_data.get('latitude')
                lon = geo_data.get('longitude')
                timezone = geo_data.get('timezone')
                location_info = f"Location: {location_name} | Coordinates: {lat:.4f}°N, {lon:.4f}°E"
                if timezone:
                    location_info += f" | Timezone: {timezone}"

                tool_results.append(f"Geocoding result: {location_info}")

            # Weather pattern: "what's the weather?", "is it raining?", "what's the forecast?", etc.
            # Extract location from query if present
            weather_location = None
            include_forecast = False

            # Forecast patterns - check these first as they are more specific
            forecast_patterns = [
                r'what\s+(?:is\s+)?(?:the\s+)?forecast',
                r'weather\s+forecast',
                r'will\s+it\s+rain\s+tomorrow',
                r'weather\s+(?:this\s+)?(?:week|weekend)',
                r'(?:next\s+)?(?:few\s+)?days.*weather',
            ]
            is_forecast_query = any(re.search(pattern, user_message, re.IGNORECASE) for pattern in forecast_patterns)
            if is_forecast_query:
                include_forecast = True

            # Weather patterns (current + forecast)
            weather_query_patterns = [
                r'what\s+(?:is\s+)?(?:the\s+)?weather',
                r'is\s+it\s+(?:raining|snowing|sunny|cloudy)',
                r'(?:what|how)\s+(?:is\s+)?(?:the\s+)?temperature',
                r'how\s+(?:warm|cold|hot)\s+is\s+it',
            ]
            is_weather_query = is_forecast_query or any(re.search(pattern, user_message, re.IGNORECASE) for pattern in weather_query_patterns)

            # Extract location from weather query ("what's the weather in Paris?")
            if is_weather_query:
                location_match = re.search(r'(?:weather|temperature|forecast|raining|snowing)\s+(?:in|at|for)\s+([^?]+)', user_message, re.IGNORECASE)
                if location_match:
                    weather_location = location_match.group(1).strip()

            if is_weather_query:
                weather_tool = WeatherTool()
                weather_data = weather_tool.execute(location=weather_location, include_forecast=include_forecast)
                import json
                weather_data_str = json.dumps(weather_data, indent=2)
                tool_calls.append(ToolCall(
                    tool_name="weather_tool",
                    parameters={"location": weather_location, "include_forecast": include_forecast},
                    result=weather_data_str,
                    success=True,
                    error=None
                ))

                # Format weather info for display
                location_name = weather_data.get('location_name', 'Unknown')
                temp_c = weather_data.get('temperature_celsius', 0)
                temp_f = weather_data.get('temperature_fahrenheit', 0)
                conditions = weather_data.get('conditions', 'Unknown')
                humidity = weather_data.get('humidity', 0)
                wind_kph = weather_data.get('wind_speed_kph', 0)

                weather_info = f"Weather in {location_name}: {temp_c:.1f}°C ({temp_f:.1f}°F), {conditions}, {humidity}% humidity, {wind_kph:.1f} km/h wind"

                if include_forecast and 'forecast_days' in weather_data:
                    forecast_count = len(weather_data['forecast_days'])
                    weather_info += f" | {forecast_count}-day forecast included"

                tool_results.append(f"Weather data: {weather_info}")

        # Build message history for context
        messages = [{"role": "system", "content": self.system_prompt}]

        # Add conversation history
        for msg in conversation.get_context_messages():
            messages.append({
                "role": msg.role.value,
                "content": msg.content
            })

        # Add current user message
        messages.append({"role": "user", "content": user_message})

        # If tools were executed, add results to context
        if tool_results:
            messages.append({
                "role": "system",
                "content": f"Tool execution results: {'; '.join(tool_results)}"
            })

        # Get response from Ollama
        response = self.ollama_client.chat(
            messages=messages,
            max_tokens=self.max_tokens
        )

        # Create response message with tool calls
        agent_message = Message(
            role=MessageRole.ASSISTANT,
            content=response.content,
            tool_calls=tool_calls
        )

        return agent_message
