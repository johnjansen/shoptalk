# Data Model: User Info Tool

**Feature**: 004-user-info-tool
**Date**: 2026-02-13

## Entities

### UserInfoTool

**Purpose**: Provides current system user and environment information when called by the agent.

**Type**: Tool (stateless service)

**Attributes**:
- None (stateless tool with no configuration)

**Methods**:

```python
def execute() -> dict[str, str]:
    """
    Returns current user and system information.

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
```

**Implementation Notes**:
- Uses `getpass.getuser()` for username
- Uses `pathlib.Path.home()` for home directory
- Uses `platform.system()` for OS type
- Uses `platform.release()` for OS version
- Uses `socket.gethostname()` for hostname
- Uses `os.getcwd()` for current directory
- No input parameters required
- Returns dictionary (easily convertible to JSON)
- All values are strings for consistency
- No caching - each call captures current state

**Dependencies**:
- Python standard library: `os`, `platform`, `getpass`, `socket`, `pathlib`

**File Location**: `src/tools/user_info_tool.py`

**Constitution Compliance**:
- ✓ One class per file (Principle II)
- ✓ Type hints on all methods (Principle III)
- ✓ No error handling (Principle V - Fail Fast)

## Entity Relationships

No relationships. UserInfoTool is a standalone utility with no dependencies on other entities.

## Data Flow

```text
User Query: "Who am I?" or "What's my username?"
    ↓
Agent interprets query
    ↓
Agent calls UserInfoTool.execute()
    ↓
UserInfoTool gathers system information via Python stdlib
    ↓
Returns dictionary: {"username": "john", "home_directory": "/Users/john", ...}
    ↓
Agent formats response for user
    ↓
User sees: "You are johnjansen, running on MacBook-Pro.local"
```

## State Management

**Stateless**: No state stored between calls. Each invocation queries current system state independently.

## Validation Rules

None. Tool returns whatever the system reports (per spec Assumptions: "System environment variables are accessible").

## Error Conditions

**Fail Fast** (per Constitution Principle V):
- If `getpass.getuser()` fails → exception bubbles up
- If `Path.home()` fails → exception bubbles up
- If `platform` calls fail → exception bubbles up
- If `socket.gethostname()` fails → exception bubbles up
- If `os.getcwd()` fails → exception bubbles up
- No try/except blocks, no error recovery

## Performance Characteristics

- **Execution Time**: <5ms (all system calls are native and fast)
- **Memory**: ~500 bytes (small dictionary with 6 string keys)
- **CPU**: Negligible (system calls only)
- **Meets Requirement**: SC-004 (<50ms execution time) ✓

## Sample Output

### macOS Example:
```python
{
    "username": "johnjansen",
    "home_directory": "/Users/johnjansen",
    "os_type": "Darwin",
    "os_version": "21.6.0",
    "hostname": "MacBook-Pro.local",
    "current_directory": "/Users/johnjansen/Documents/shoptalk"
}
```

### Linux Example:
```python
{
    "username": "ubuntu",
    "home_directory": "/home/ubuntu",
    "os_type": "Linux",
    "os_version": "5.15.0-58-generic",
    "hostname": "ip-172-31-45-12",
    "current_directory": "/home/ubuntu/projects/shoptalk"
}
```

### Windows Example:
```python
{
    "username": "JohnDoe",
    "home_directory": "C:\\Users\\JohnDoe",
    "os_type": "Windows",
    "os_version": "10",
    "hostname": "DESKTOP-ABC123",
    "current_directory": "C:\\Users\\JohnDoe\\Documents\\shoptalk"
}
```

All outputs are cross-platform compatible, with consistent key names and string values.

## Data Structure Type Hints

```python
from typing import Dict  # Or use dict[str, str] for Python 3.9+

# Return type:
Dict[str, str]  # All keys are strings, all values are strings

# Example annotation:
def execute(self) -> Dict[str, str]:
    ...
```

## JSON Serialization

The dictionary is JSON-serializable without any custom encoding:
```python
import json

user_info = tool.execute()
json_string = json.dumps(user_info, indent=2)
# Agent can parse this easily
```

Example JSON:
```json
{
  "username": "johnjansen",
  "home_directory": "/Users/johnjansen",
  "os_type": "Darwin",
  "os_version": "21.6.0",
  "hostname": "MacBook-Pro.local",
  "current_directory": "/Users/johnjansen/Documents/shoptalk"
}
```
