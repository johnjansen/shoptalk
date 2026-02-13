# Quickstart: User Info Tool

**Feature**: 004-user-info-tool
**Date**: 2026-02-13

## Overview

The User Info Tool provides comprehensive system user and environment information for the ShopTalk agent. This enables the agent to answer user-context queries with accurate details about the current user, system, and environment.

## Basic Usage

### Agent Interaction

**User asks about identity/system:**
```text
User: Who am I?
Agent: [calls UserInfoTool] You are johnjansen, running on MacBook-Pro.local with macOS.

User: What's my username?
Agent: [calls UserInfoTool] Your username is johnjansen.

User: What is my home directory?
Agent: [calls UserInfoTool] Your home directory is /Users/johnjansen.

User: What operating system am I using?
Agent: [calls UserInfoTool] You are using Darwin (macOS) version 21.6.0.

User: What's my hostname?
Agent: [calls UserInfoTool] Your machine hostname is MacBook-Pro.local.

User: What is my current directory?
Agent: [calls UserInfoTool] Your current working directory is /Users/johnjansen/Documents/shoptalk.
```

### Direct Tool Call

```python
from src.tools.user_info_tool import UserInfoTool

# Create tool instance
tool = UserInfoTool()

# Get current user info
info = tool.execute()
print(info)
# Output:
# {
#     'username': 'johnjansen',
#     'home_directory': '/Users/johnjansen',
#     'os_type': 'Darwin',
#     'os_version': '21.6.0',
#     'hostname': 'MacBook-Pro.local',
#     'current_directory': '/Users/johnjansen/Documents/shoptalk'
# }
```

## Integration with Agent

### Tool Registration

```python
# In src/services/agent_service.py or wherever tools are registered

from src.tools.user_info_tool import UserInfoTool

class AgentService:
    def __init__(self):
        self.tools = {
            'datetime': DateTimeTool(),
            'user_info': UserInfoTool(),
            # other tools...
        }

    def execute_tool(self, tool_name: str):
        if tool_name == 'user_info':
            return self.tools['user_info'].execute()
```

### Agent Decision Flow

```text
1. User: "Who am I?"
2. Agent analyzes query → identifies user-info intent
3. Agent calls user_info tool
4. Tool returns: {"username": "johnjansen", "home_directory": "/Users/johnjansen", ...}
5. Agent parses dictionary
6. Agent formats human-readable response
7. Agent responds: "You are johnjansen, your home directory is /Users/johnjansen..."
```

## Output Format

### Dictionary Structure

```python
{
    "username": str,           # Current system username (login name)
    "home_directory": str,     # Full path to user's home directory
    "os_type": str,           # Operating system type ("Darwin", "Linux", "Windows")
    "os_version": str,        # Operating system version/release
    "hostname": str,          # Machine hostname/computer name
    "current_directory": str  # Current working directory path
}
```

### Cross-Platform Examples

**macOS**:
```python
{
    "username": "johnjansen",
    "home_directory": "/Users/johnjansen",
    "os_type": "Darwin",
    "os_version": "21.6.0",
    "hostname": "MacBook-Pro.local",
    "current_directory": "/Users/johnjansen/Documents/project"
}
```

**Linux**:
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

**Windows**:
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

## Parsing the Output

### Extract Specific Fields

```python
info = tool.execute()

# Access individual fields
username = info["username"]
home_dir = info["home_directory"]
os_name = info["os_type"]
hostname = info["hostname"]

# Format for display
print(f"User: {username}")
print(f"Home: {home_dir}")
print(f"OS: {os_name} ({info['os_version']})")
print(f"Host: {hostname}")
```

### Convert to JSON

```python
import json

info = tool.execute()
json_string = json.dumps(info, indent=2)
print(json_string)
```

### Agent Formatting Examples

```python
# Concise summary
summary = f"{info['username']}@{info['hostname']} ({info['os_type']})"
# Output: "johnjansen@MacBook-Pro.local (Darwin)"

# Detailed view
details = f"""
User: {info['username']}
Home: {info['home_directory']}
OS: {info['os_type']} {info['os_version']}
Hostname: {info['hostname']}
Current Dir: {info['current_directory']}
"""
```

## Common Scenarios

### Scenario 1: Username Query

```text
User: What's my username?
Tool Output: {"username": "johnjansen", ...}
Agent Response: "Your username is johnjansen."
```

### Scenario 2: Home Directory Query

```text
User: Where is my home directory?
Tool Output: {"home_directory": "/Users/johnjansen", ...}
Agent Response: "Your home directory is at /Users/johnjansen."
```

### Scenario 3: OS Query

```text
User: What operating system am I using?
Tool Output: {"os_type": "Darwin", "os_version": "21.6.0", ...}
Agent Response: "You are using Darwin (macOS) version 21.6.0."
```

### Scenario 4: Comprehensive "Who am I?"

```text
User: Who am I?
Tool Output: {all fields}
Agent Response: "You are johnjansen, running on MacBook-Pro.local with Darwin (macOS).
Your home directory is /Users/johnjansen and you're currently in /Users/johnjansen/Documents/shoptalk."
```

### Scenario 5: Hostname Query

```text
User: What's my computer's name?
Tool Output: {"hostname": "MacBook-Pro.local", ...}
Agent Response: "Your computer's hostname is MacBook-Pro.local."
```

### Scenario 6: Current Directory Query

```text
User: What directory am I in?
Tool Output: {"current_directory": "/Users/johnjansen/Documents/shoptalk", ...}
Agent Response: "You are currently in /Users/johnjansen/Documents/shoptalk."
```

## Performance

- **Execution Time**: <5ms per call
- **Memory**: ~500 bytes per dictionary
- **Caching**: None (always fresh data from system)
- **Thread Safety**: Yes (reads only, no shared state)

## Validation

### Manual Testing

```bash
# Run ShopTalk
uvx --from git+https://github.com/johnjansen/shoptalk shoptalk

# Ask user-info questions
> Who am I?
> What's my username?
> What is my home directory?
> What operating system am I using?
> What's my hostname?
> What is my current directory?
```

### Verify Output Accuracy

```python
import os
import getpass
import socket
from pathlib import Path
import platform

# Verify each field matches system commands:
info = tool.execute()

assert info["username"] == getpass.getuser()
assert info["home_directory"] == str(Path.home())
assert info["os_type"] == platform.system()
assert info["os_version"] == platform.release()
assert info["hostname"] == socket.gethostname()
assert info["current_directory"] == os.getcwd()
```

### Compare with Shell Commands

```bash
# macOS/Linux verification:
whoami                    # Should match username
echo $HOME                # Should match home_directory
uname -s                  # Should match os_type
uname -r                  # Should match os_version
hostname                  # Should match hostname
pwd                       # Should match current_directory

# Windows verification:
echo %USERNAME%           # Should match username
echo %USERPROFILE%        # Should match home_directory
ver                       # Should match os_version
hostname                  # Should match hostname
cd                        # Should match current_directory
```

## Troubleshooting

### Issue: Username returns different value than expected

**Cause**: Running as different user (sudo, docker, etc.)
**Expected Behavior**: Tool returns current effective user, not original user
**Solution**: This is correct behavior per spec

### Issue: Home directory points to wrong location

**Cause**: Custom HOME environment variable or container environment
**Expected Behavior**: Tool returns what system reports
**Solution**: User should fix system configuration

### Issue: OS version missing or "unknown"

**Cause**: `platform.release()` returns empty string on some systems
**Expected Behavior**: Tool returns available information (per spec)
**Solution**: This is acceptable per edge case documentation

### Issue: Tool fails with exception

**Expected Behavior**: Fail fast (Constitution Principle V)
**Solution**: Check system permissions and environment, fix underlying issue

## Next Steps

After implementing the user info tool:

1. Register tool with agent service
2. Test with manual queries
3. Verify cross-platform compatibility (if possible)
4. Confirm output accuracy (matches system commands)
5. Check performance (<50ms per call)

See `tasks.md` for detailed implementation tasks.
