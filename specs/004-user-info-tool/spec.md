# Feature Specification: User Info Tool

**Feature Branch**: `004-user-info-tool`
**Created**: 2026-02-13
**Status**: Draft
**Input**: User description: "our system needs a tool to identify the current user in as much detail as possible"

## User Scenarios

### User Story 1 - System User Information Retrieval (Priority: P1) 🎯 MVP

Users need the agent to provide information about the current system user when asked, including username, home directory, operating system, hostname, and current working directory.

**Why this priority**: This is the core functionality - enabling the agent to answer user-context queries with accurate system information. Without this, the agent cannot provide information about the current user or system environment.

**Independent Validation**: Can be validated by asking the agent "Who am I?" or "What's my username?" and verifying it returns accurate system user information.

**Acceptance Scenarios**:

1. **Given** the agent is running, **When** user asks "What is my username?", **Then** the agent calls the user_info tool and provides the current system username
2. **Given** the agent is running, **When** user asks "What is my home directory?", **Then** the agent calls the user_info tool and provides the full path to the user's home directory
3. **Given** the agent is running, **When** user asks "What operating system am I using?", **Then** the agent calls the user_info tool and provides the OS type and version (e.g., "macOS 14.2", "Linux 6.1.0", "Windows 11")
4. **Given** the agent is running, **When** user asks "What is my hostname?", **Then** the agent calls the user_info tool and provides the machine hostname
5. **Given** the agent is running, **When** user asks "Who am I?", **Then** the agent provides a comprehensive summary of user information (username, home directory, OS, hostname)
6. **Given** the agent is running, **When** user asks "What is my current directory?", **Then** the agent calls the user_info tool and provides the current working directory path

---

### Edge Cases

- What happens when username cannot be determined? (Expected to return whatever the system reports, or fail fast with clear error)
- What happens when home directory doesn't exist? (Return the path even if directory doesn't exist - system configuration issue)
- What happens if OS version cannot be determined? (Return OS type only, version as "unknown")
- What happens when running in a container or virtualized environment? (Returns container/VM user info, not host info - expected behavior)

## Requirements

### Functional Requirements

- **FR-001**: System MUST provide a tool callable by the agent that returns current user information
- **FR-002**: The user_info tool MUST return at minimum: username, home directory path, OS type
- **FR-003**: The user_info tool SHOULD return when available: hostname, OS version, current working directory
- **FR-004**: The tool MUST capture the current system state at the moment it is called
- **FR-005**: The tool MUST be available to the agent throughout the conversation session
- **FR-006**: The agent MUST be able to call the user_info tool autonomously when answering user-context queries
- **FR-007**: The tool output MUST be structured (e.g., dictionary/JSON format) for easy parsing by the agent

### Key Entities

- **UserInfoTool**: Tool that provides system user information
  - Input: None (captures current user/system state when called)
  - Output: Structured data containing:
    - username: Current system username (login name)
    - home_directory: Full path to user's home directory
    - os_type: Operating system type (e.g., "Darwin", "Linux", "Windows")
    - os_version: Operating system version (if available)
    - hostname: Machine hostname/computer name
    - current_directory: Current working directory path

## Success Criteria

### Measurable Outcomes

- **SC-001**: Agent can respond to "Who am I?" queries with accurate username and system information
- **SC-002**: All user information fields match actual system configuration (verified against `whoami`, `hostname`, `pwd` commands)
- **SC-003**: Agent provides user information in human-understandable format when asked
- **SC-004**: Tool executes in under 50ms (near-instantaneous response)

## Assumptions

- System environment variables are accessible (USER, HOME, etc.)
- Python standard library modules are available (os, platform, getpass, socket)
- Current user has necessary permissions to query system information
- Agent will interpret user-context queries and call the tool appropriately
- User information is stable during conversation session (no user switching mid-conversation)
- Tool runs in same security context as the shoptalk process

## Dependencies

- Python standard library: os, platform, getpass, socket, pathlib
- Existing agent tool execution framework (file_tool pattern)
- No external dependencies required

## Out of Scope

- User authentication or verification (assumes current user is authorized)
- Multi-user session tracking (only current user)
- User permission/group enumeration
- User account history or login times
- Environment variable listing (beyond what's needed for user info)
- System resource usage (CPU, memory, disk space)
- Network interface information
- Running process enumeration
- Sudo/administrator privilege detection
