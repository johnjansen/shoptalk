"""User info tool for providing system user information."""

import os
import getpass
import socket
from pathlib import Path
from platform import system, release


class UserInfoTool:
    """Tool that provides current system user and environment information."""

    def execute(self) -> dict[str, str]:
        """Returns current user and system information.

        Returns:
            dict[str, str]: Dictionary containing user and system information with keys:
                - username: Current system username (login name)
                - home_directory: Full path to user's home directory
                - os_type: Operating system type ("Darwin", "Linux", "Windows")
                - os_version: Operating system version/release
                - hostname: Machine hostname/computer name
                - current_directory: Current working directory path

        Example:
            >>> tool = UserInfoTool()
            >>> tool.execute()
            {
                'username': 'johnjansen',
                'home_directory': '/Users/johnjansen',
                'os_type': 'Darwin',
                'os_version': '21.6.0',
                'hostname': 'MacBook-Pro.local',
                'current_directory': '/Users/johnjansen/Documents/project'
            }
        """
        username = getpass.getuser()
        home_directory = str(Path.home())
        os_type = system()
        os_version = release()
        hostname = socket.gethostname()
        current_directory = os.getcwd()

        return {
            "username": username,
            "home_directory": home_directory,
            "os_type": os_type,
            "os_version": os_version,
            "hostname": hostname,
            "current_directory": current_directory
        }
