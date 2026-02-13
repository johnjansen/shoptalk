"""DateTime tool for providing current timestamp in ISO8601 format."""

from datetime import datetime, timezone


class DateTimeTool:
    """Tool that provides current date and time in ISO8601 format."""

    def execute(self) -> str:
        """Returns current UTC datetime in ISO8601 format with Z suffix.

        Returns:
            str: ISO8601 formatted timestamp (e.g., "2026-02-13T22:30:45.123456Z")

        Example:
            >>> tool = DateTimeTool()
            >>> tool.execute()
            '2026-02-13T22:30:45.123456Z'
        """
        timestamp = datetime.now(timezone.utc).isoformat()
        # Replace +00:00 with Z for standard UTC notation
        return timestamp.replace('+00:00', 'Z')
