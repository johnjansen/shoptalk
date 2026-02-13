# Research: DateTime Tool

**Feature**: 003-datetime-tool
**Date**: 2026-02-13
**Status**: Complete

## Research Questions

### Q1: How to generate ISO8601 timestamps in Python?

**Decision**: Use `datetime.datetime.now(timezone.utc).isoformat()`

**Rationale**:
- Python's standard library `datetime` module includes built-in ISO8601 formatting via `.isoformat()` method
- `timezone.utc` ensures UTC timezone (Z suffix in output)
- `datetime.now()` captures current system time at the moment of call
- Microsecond precision included automatically (e.g., "2026-02-13T22:30:45.123456Z")
- No external dependencies required
- Meets all functional requirements (FR-002, FR-003, FR-004)

**Alternatives Considered**:
1. **`datetime.utcnow().isoformat() + "Z"`**: Deprecated in Python 3.12+, doesn't include timezone awareness
2. **`strftime()` with custom format**: More verbose, requires manual timezone suffix, less readable
3. **External library (arrow, pendulum)**: Unnecessary overhead for simple timestamp generation
4. **`time.time()` with manual formatting**: More complex, error-prone, doesn't provide ISO8601 directly

**Example Output**:
```python
from datetime import datetime, timezone

timestamp = datetime.now(timezone.utc).isoformat()
# Output: "2026-02-13T22:30:45.123456+00:00"
# Or with Z suffix: "2026-02-13T22:30:45.123456Z"
```

### Q2: Should we use +00:00 or Z suffix for UTC timezone?

**Decision**: Use Z suffix (by replacing "+00:00" with "Z")

**Rationale**:
- Spec explicitly mentions Z suffix as acceptable (see spec.md line 61)
- Z is more concise and widely recognized as UTC
- Common in JSON APIs and web standards
- Both formats are ISO8601 compliant

**Implementation**:
```python
timestamp = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
```

### Q3: What precision level for timestamps?

**Decision**: Microsecond precision (6 decimal places)

**Rationale**:
- Default precision from Python's `datetime.now()`
- Spec states "microsecond precision is sufficient" (see Assumptions)
- Meets SC-004 requirement (tool executes in <10ms, no nanosecond precision needed)
- Example: "2026-02-13T22:30:45.123456Z"

**Alternatives Considered**:
- **Second precision**: Too coarse, loses sub-second timing information
- **Nanosecond precision**: Overkill for prototype, not natively supported by Python datetime

### Q4: How should the tool integrate with the agent?

**Decision**: Follow existing file_tool pattern in the codebase

**Rationale**:
- Research of existing codebase (from feature 001-agentic-cli-chat) shows file_tool pattern already established
- Agent service likely has tool registration mechanism
- Tool should be a callable object with `.execute()` or `.__call__()` method
- Returns structured data (string in this case) for agent to interpret

**Integration Pattern**:
```python
class DateTimeTool:
    def execute(self) -> str:
        """Returns current datetime in ISO8601 format."""
        timestamp = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        return timestamp
```

## Best Practices

### Python datetime Best Practices

1. **Always use timezone-aware datetime objects**: Use `timezone.utc` instead of deprecated `utcnow()`
2. **Prefer .isoformat() over strftime()**: More readable, less error-prone
3. **Import from datetime module directly**: `from datetime import datetime, timezone`
4. **No exception handling needed**: Per Constitution Principle V (Fail Fast), let system clock errors bubble up

### ISO8601 Format Notes

- **Full format**: `YYYY-MM-DDTHH:MM:SS.ffffff+HH:MM`
- **UTC with Z suffix**: `YYYY-MM-DDTHH:MM:SS.ffffffZ`
- **Date separator**: `-` (hyphen)
- **Time separator**: `:` (colon)
- **Date-time separator**: `T`
- **Fractional seconds**: `.` (period) followed by 1-6 digits

## No Further Research Required

This is a straightforward implementation using Python standard library. No additional research, POC, or experimentation needed.
