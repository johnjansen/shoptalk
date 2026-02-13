# Quickstart: DateTime Tool

**Feature**: 003-datetime-tool
**Date**: 2026-02-13

## Overview

The DateTime Tool provides the current date and time in ISO8601 format for the ShopTalk agent. This enables the agent to answer time-related queries with accurate, real-time information.

## Basic Usage

### Agent Interaction

**User asks about time:**
```text
User: What time is it?
Agent: [calls DateTimeTool] The current time is 2026-02-13 at 22:30:45 UTC.

User: What is today's date?
Agent: [calls DateTimeTool] Today is February 13, 2026.

User: What time and date is it?
Agent: [calls DateTimeTool] It's 22:30:45 UTC on Thursday, February 13, 2026.
```

### Direct Tool Call

```python
from src.tools.datetime_tool import DateTimeTool

# Create tool instance
tool = DateTimeTool()

# Get current timestamp
timestamp = tool.execute()
print(timestamp)
# Output: "2026-02-13T22:30:45.123456Z"
```

## Integration with Agent

### Tool Registration

```python
# In src/services/agent_service.py or wherever tools are registered

from src.tools.datetime_tool import DateTimeTool

class AgentService:
    def __init__(self):
        self.tools = {
            'datetime': DateTimeTool(),
            # other tools...
        }

    def execute_tool(self, tool_name: str):
        if tool_name == 'datetime':
            return self.tools['datetime'].execute()
```

### Agent Decision Flow

```text
1. User: "What time is it?"
2. Agent analyzes query → identifies time-related intent
3. Agent calls datetime tool
4. Tool returns: "2026-02-13T22:30:45.123456Z"
5. Agent parses ISO8601 timestamp
6. Agent formats human-readable response
7. Agent responds: "The current time is 22:30:45 UTC"
```

## Output Format

### ISO8601 Timestamp Structure

```text
"2026-02-13T22:30:45.123456Z"
 ^^^^-^^-^^T^^:^^:^^.^^^^^^Z
 │   │  │  │ │  │  │      └─ UTC timezone indicator
 │   │  │  │ │  │  └──────── Microseconds (6 digits)
 │   │  │  │ │  └─────────── Seconds (00-59)
 │   │  │  │ └────────────── Minutes (00-59)
 │   │  │  └───────────────── Hours (00-23, 24-hour format)
 │   │  └──────────────────── Day (01-31)
 │   └─────────────────────── Month (01-12)
 └─────────────────────────── Year (4 digits)
```

### Parsing the Output

```python
from datetime import datetime

# Parse ISO8601 string back to datetime object
timestamp_str = "2026-02-13T22:30:45.123456Z"
dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))

# Extract components
print(dt.year)        # 2026
print(dt.month)       # 2
print(dt.day)         # 13
print(dt.hour)        # 22
print(dt.minute)      # 30
print(dt.second)      # 45
print(dt.microsecond) # 123456

# Format for user display
print(dt.strftime("%B %d, %Y at %H:%M:%S UTC"))
# Output: "February 13, 2026 at 22:30:45 UTC"
```

## Common Scenarios

### Scenario 1: Time Check

```text
User: What time is it?
Tool Output: "2026-02-13T22:30:45.123456Z"
Agent Response: "It's 22:30:45 UTC (10:30 PM)."
```

### Scenario 2: Date Check

```text
User: What's today's date?
Tool Output: "2026-02-13T22:30:45.123456Z"
Agent Response: "Today is February 13, 2026."
```

### Scenario 3: Full DateTime

```text
User: What time and date is it?
Tool Output: "2026-02-13T22:30:45.123456Z"
Agent Response: "It's Thursday, February 13, 2026 at 10:30:45 PM UTC."
```

### Scenario 4: Multiple Calls

```text
User: What time is it?
Agent: [calls tool] "It's 22:30:45 UTC."

[2 minutes later]

User: What time is it now?
Agent: [calls tool again] "It's 22:32:18 UTC."
```

Note: Each call returns current time, not cached value.

## Performance

- **Execution Time**: <1ms per call
- **Memory**: ~100 bytes per string
- **Caching**: None (always fresh data)
- **Thread Safety**: Yes (stateless operation)

## Validation

### Manual Testing

```bash
# Run ShopTalk
uvx --from git+https://github.com/johnjansen/shoptalk shoptalk

# Ask time-related questions
> What time is it?
> What is today's date?
> What time and date is it?
```

### Verify Output Format

```python
import re

timestamp = tool.execute()

# Check ISO8601 format
pattern = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z$'
assert re.match(pattern, timestamp), f"Invalid format: {timestamp}"

# Verify it's recent (within 1 second of now)
from datetime import datetime, timezone
dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
now = datetime.now(timezone.utc)
diff = abs((now - dt).total_seconds())
assert diff < 1.0, f"Timestamp not current: {diff}s difference"
```

## Troubleshooting

### Issue: Tool returns wrong timezone

**Cause**: Using `datetime.now()` without `timezone.utc` parameter
**Fix**: Always use `datetime.now(timezone.utc)`

### Issue: Missing Z suffix

**Cause**: Using `.isoformat()` without replacing "+00:00"
**Fix**: Apply `.replace('+00:00', 'Z')` after `.isoformat()`

### Issue: System clock inaccurate

**Expected Behavior**: Tool returns whatever system reports (per spec)
**Solution**: User should fix system clock, tool does not validate accuracy

## Next Steps

After implementing the datetime tool:

1. Register tool with agent service
2. Test with manual queries
3. Verify ISO8601 format compliance
4. Confirm timestamp accuracy (within 1 second)
5. Check performance (<10ms per call)

See `tasks.md` for detailed implementation tasks.
