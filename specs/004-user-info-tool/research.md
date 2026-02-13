# Research: User Info Tool

**Feature**: 004-user-info-tool
**Date**: 2026-02-13
**Status**: Complete

## Research Questions

### Q1: How to get username cross-platform in Python?

**Decision**: Use `getpass.getuser()` as primary method

**Rationale**:
- Python standard library `getpass` module provides `getuser()` function
- Works consistently across Windows, macOS, and Linux
- Returns current user's login name
- Preferred over `os.getlogin()` which can fail in some environments (cron jobs, Docker containers)
- More reliable than environment variables (USER, USERNAME) which may not be set

**Alternatives Considered**:
1. **`os.getlogin()`**: Can fail in non-TTY environments (cron, Docker), less robust
2. **`os.environ.get('USER')` or `os.environ.get('USERNAME')`**: Not guaranteed to exist, varies by platform
3. **`pwd.getpwuid(os.getuid()).pw_name` (Unix only)**: Not cross-platform, requires pwd module

**Implementation**:
```python
import getpass
username = getpass.getuser()  # Returns string like "johnjansen"
```

### Q2: How to get home directory path?

**Decision**: Use `pathlib.Path.home()`

**Rationale**:
- Python 3.5+ pathlib provides `.home()` method
- Cross-platform (works on Windows, macOS, Linux)
- Returns Path object (can convert to string if needed)
- More modern and reliable than `os.path.expanduser('~')`
- Handles edge cases better (missing HOME environment variable)

**Alternatives Considered**:
1. **`os.path.expanduser('~')`**: Older approach, returns string, less robust
2. **`os.environ.get('HOME')` or `os.environ.get('USERPROFILE')`**: Platform-specific, not guaranteed

**Implementation**:
```python
from pathlib import Path
home_directory = str(Path.home())  # Returns "/Users/johnjansen" or "C:\\Users\\johnjansen"
```

### Q3: How to get OS type and version?

**Decision**: Use `platform.system()` for type and `platform.version()` or `platform.release()` for version

**Rationale**:
- Python `platform` module provides comprehensive OS information
- `platform.system()` returns: "Darwin" (macOS), "Linux", "Windows", "Java" (Jython)
- `platform.version()` returns build/version string (detailed but may be verbose)
- `platform.release()` returns kernel release (e.g., "21.6.0" for macOS, "5.15.0-58-generic" for Linux)
- For user-friendly output: `platform.platform()` combines everything

**Alternatives Considered**:
1. **`sys.platform`**: Less user-friendly ("darwin", "linux", "win32"), not human-readable
2. **`os.name`**: Too generic ("posix", "nt", "java"), not informative enough
3. **Parsing `/etc/os-release` (Linux only)**: Not cross-platform

**Implementation**:
```python
import platform

os_type = platform.system()  # "Darwin", "Linux", "Windows"
os_version = platform.release()  # "21.6.0", "5.15.0-58", "10"
os_full = platform.platform()  # "macOS-14.2-arm64-arm-64bit"
```

### Q4: How to get hostname?

**Decision**: Use `socket.gethostname()`

**Rationale**:
- Python `socket` module provides `gethostname()` function
- Returns machine's network hostname
- Cross-platform (Windows, macOS, Linux)
- Simple, fast, no dependencies
- Returns hostname as configured in system

**Alternatives Considered**:
1. **`platform.node()`**: Similar but less commonly used, same underlying call
2. **`os.uname().nodename` (Unix only)**: Not cross-platform
3. **Environment variables (`HOSTNAME`, `COMPUTERNAME`)**: Not guaranteed, platform-specific

**Implementation**:
```python
import socket
hostname = socket.gethostname()  # Returns "MacBook-Pro.local" or "ubuntu-server"
```

### Q5: How to get current working directory?

**Decision**: Use `os.getcwd()`

**Rationale**:
- Python standard library `os` module provides `getcwd()` (Get Current Working Directory)
- Returns absolute path as string
- Cross-platform
- Standard approach, widely used
- Returns path at moment of call (not when process started)

**Alternatives Considered**:
1. **`pathlib.Path.cwd()`**: Returns Path object instead of string (could use for consistency)
2. **`os.path.abspath('.')`**: More complex, unnecessary conversion

**Implementation**:
```python
import os
current_directory = os.getcwd()  # Returns "/Users/johnjansen/Documents/project"
```

### Q6: What data structure to return?

**Decision**: Return Python dictionary (dict) with string keys and string values

**Rationale**:
- Easy to convert to JSON for agent parsing (meets FR-007)
- Clear key-value structure: `{"username": "john", "home_directory": "/Users/john", ...}`
- Type hints straightforward: `Dict[str, str]` or `dict[str, str]` (Python 3.9+)
- Agent can easily extract specific fields or format for display
- Consistent with other tool patterns in codebase

**Structure**:
```python
{
    "username": str,           # From getpass.getuser()
    "home_directory": str,     # From Path.home()
    "os_type": str,           # From platform.system()
    "os_version": str,        # From platform.release() or platform.version()
    "hostname": str,          # From socket.gethostname()
    "current_directory": str  # From os.getcwd()
}
```

**Alternatives Considered**:
1. **Pydantic model**: Overkill for simple data structure, adds dependency
2. **Named tuple**: Less flexible, harder to extend
3. **JSON string**: Requires parsing by agent, less convenient

### Q7: How should the tool handle missing/unavailable information?

**Decision**: Fail fast - let exceptions bubble up (Constitution Principle V)

**Rationale**:
- Per Constitution Principle V (Fail Fast), no error handling required
- If `getpass.getuser()` fails → let it raise exception
- If `Path.home()` fails → let it raise exception
- Loud failures provide immediate feedback during development
- User can see exact error message and fix environment issues

**No try/except blocks needed**:
```python
# Correct (fail fast):
def execute(self) -> dict[str, str]:
    username = getpass.getuser()  # May raise exception - that's OK
    return {"username": username, ...}

# Incorrect (don't do this for prototype):
def execute(self) -> dict[str, str]:
    try:
        username = getpass.getuser()
    except Exception as e:
        username = "unknown"  # ❌ Silent failure, hides problems
    return {"username": username, ...}
```

## Best Practices

### Python Standard Library Usage

1. **Prefer modern APIs**: Use `pathlib` over `os.path` when available
2. **Use robust methods**: `getpass.getuser()` over `os.getlogin()`
3. **Cross-platform first**: Test that all methods work on Windows, macOS, Linux
4. **Type hints**: All methods should return `str` or `dict[str, str]`

### Tool Integration Pattern

Follow existing tool pattern from feature 003 (datetime_tool):
```python
class UserInfoTool:
    def execute(self) -> dict[str, str]:
        """Returns current user and system information."""
        # Implementation here
        return info_dict
```

### Performance Considerations

All system calls should be fast (<50ms total):
- `getpass.getuser()`: <1ms
- `Path.home()`: <1ms
- `platform.system/release()`: <1ms
- `socket.gethostname()`: <1ms
- `os.getcwd()`: <1ms

**Total**: ~5ms expected, well under 50ms requirement (SC-004)

## No Further Research Required

All system information can be gathered using Python standard library. No external dependencies, no complex integrations, no POC needed.
