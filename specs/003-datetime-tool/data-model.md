# Data Model: DateTime Tool

**Feature**: 003-datetime-tool
**Date**: 2026-02-13

## Entities

### DateTimeTool

**Purpose**: Provides current date and time in ISO8601 format when called by the agent.

**Type**: Tool (stateless service)

**Attributes**:
- None (stateless tool with no configuration)

**Methods**:

```python
def execute() -> str:
    """
    Returns current UTC datetime in ISO8601 format with Z suffix.

    Returns:
        str: ISO8601 formatted timestamp (e.g., "2026-02-13T22:30:45.123456Z")

    Example:
        >>> tool = DateTimeTool()
        >>> tool.execute()
        '2026-02-13T22:30:45.123456Z'
    """
```

**Implementation Notes**:
- Uses `datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')`
- No input parameters required
- Returns string, not datetime object (for agent readability)
- Microsecond precision (6 decimal places)
- Always returns UTC timezone (Z suffix)
- No caching - each call captures current moment

**Dependencies**:
- Python standard library: `datetime.datetime`, `datetime.timezone`

**File Location**: `src/tools/datetime_tool.py`

**Constitution Compliance**:
- ✓ One class per file (Principle II)
- ✓ Type hints on all methods (Principle III)
- ✓ No error handling (Principle V - Fail Fast)

## Entity Relationships

No relationships. DateTimeTool is a standalone utility with no dependencies on other entities.

## Data Flow

```text
User Query: "What time is it?"
    ↓
Agent interprets query
    ↓
Agent calls DateTimeTool.execute()
    ↓
DateTimeTool captures current time
    ↓
Returns ISO8601 string: "2026-02-13T22:30:45.123456Z"
    ↓
Agent formats response for user
    ↓
User sees: "The current time is 2026-02-13 at 22:30:45 UTC"
```

## State Management

**Stateless**: No state stored between calls. Each invocation captures current system time independently.

## Validation Rules

None. Tool returns whatever the system clock reports (per spec Assumptions: "System clock is reasonably accurate").

## Error Conditions

**Fail Fast** (per Constitution Principle V):
- If system clock unavailable → OSError bubbles up
- If datetime import fails → ImportError bubbles up
- No try/except blocks, no error recovery

## Performance Characteristics

- **Execution Time**: <1ms (Python datetime.now() is native C call)
- **Memory**: ~100 bytes (single string allocation)
- **CPU**: Negligible (single system call)
- **Meets Requirement**: SC-004 (<10ms execution time) ✓

## Sample Output

```text
"2026-02-13T22:30:45.123456Z"  # Full microsecond precision
"2026-12-31T23:59:59.999999Z"  # End of year
"2026-01-01T00:00:00.000000Z"  # Start of day
```

All outputs are UTC (Z suffix), ISO8601 compliant, with microsecond precision.
