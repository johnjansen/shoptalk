<!--
========================================
SYNC IMPACT REPORT: Constitution v1.0.0
========================================
Version Change: [TEMPLATE] → 1.0.0 (Initial Ratification)

Modified Principles:
- PRINCIPLE_1: Prototype Velocity (NEW)
- PRINCIPLE_2: One Class Per File (NEW)
- PRINCIPLE_3: Type Safety via ty (NEW)
- PRINCIPLE_4: Modern Tooling: uv (NEW)
- PRINCIPLE_5: Fail Fast (NEW)

Added Sections:
- Technology Stack
- Prototype Constraints

Removed Sections:
- None (initial version)

Templates Requiring Updates:
✅ plan-template.md - Updated Constitution Check section to reflect no-test prototype
✅ spec-template.md - Updated to clarify edge cases are documented but not tested
✅ tasks-template.md - Updated to remove test tasks and TDD workflow for prototypes

Follow-up TODOs:
- None

Date: 2026-02-13
-->

# ShopTalk Constitution

## Core Principles

### I. Prototype Velocity

**Purpose**: Maximize learning speed over production robustness.

- Code MUST prioritize rapid iteration and experimentation
- NO unit tests, NO integration tests, NO contract tests required
- NO defensive error trapping or exception handling required
- Code MAY fail loudly and immediately when assumptions break
- Complexity justification NOT required for prototype features

**Rationale**: This is a prototype for exploring ideas quickly. Production-grade practices (TDD, error handling, defensive programming) slow down the discovery process. Fail-fast behavior provides immediate feedback during development.

### II. One Class Per File

**Purpose**: Maintain navigable, predictable code structure.

- Each Python file MUST contain exactly one class definition
- File name MUST match class name in snake_case (e.g., `user_manager.py` → `class UserManager`)
- Module-level functions MAY exist for class-related utilities
- NO multiple class definitions per file

**Rationale**: Simple 1:1 mapping between files and classes makes navigation intuitive and reduces cognitive overhead when working in unfamiliar code areas.

### III. Type Safety via ty

**Purpose**: Catch type errors early without runtime overhead.

- All function signatures MUST include type hints
- All class attributes MUST be type-annotated
- `ty` MUST pass with zero errors before any commit
- Type hints MUST be specific (avoid `Any` unless truly necessary)

**Rationale**: Type hints document intent, catch bugs during development (via `ty`), and enable better IDE support without slowing down runtime or requiring test coverage.

### IV. Modern Tooling: uv

**Purpose**: Fast, reliable dependency management.

- `uv` MUST be used for all package installation and management
- NO `pip` or `poetry` usage
- Dependencies MUST be declared in `pyproject.toml`
- Lock file (`uv.lock`) MUST be committed

**Rationale**: `uv` is significantly faster than traditional Python package managers and provides reproducible builds without the complexity of poetry or manual pip requirements files.

### V. Fail Fast

**Purpose**: Surface problems immediately during development.

- Code MUST NOT catch exceptions unless handling is business-critical
- Assertions SHOULD be used liberally to validate assumptions
- NO generic `except:` or `except Exception:` blocks
- Let Python's default error messages bubble up

**Rationale**: For prototypes, silent failures waste time. Loud, immediate failures provide clear feedback about what broke and where, accelerating the debug cycle.

## Technology Stack

**Language**: Python 3.11+
**Package Manager**: uv
**Type Checker**: ty
**Code Style**: Black (if used, optional for prototypes)
**Testing Framework**: None (prototype does not require tests)

## Prototype Constraints

**What This Project Is NOT:**

- NOT production-ready code
- NOT intended for end users or deployment
- NOT designed for maintainability beyond the prototype phase
- NOT required to handle edge cases gracefully

**What This Project IS:**

- Experimental code for exploring ideas quickly
- Optimized for developer iteration speed
- Expected to fail loudly when used incorrectly
- A foundation for learning what to build properly later

## Governance

### Authority

This constitution is the definitive source of truth for development practices. When in doubt, refer to these principles.

### Amendments

- Amendments MAY be made at any time by updating this file
- Version MUST be incremented according to semantic versioning:
  - **MAJOR**: Backward-incompatible changes (e.g., removing a principle, changing from prototype to production)
  - **MINOR**: New principles or sections added
  - **PATCH**: Clarifications, typo fixes, non-semantic changes
- Amendments SHOULD include rationale in commit message

### Compliance

- All commits MUST pass `ty` type checking (Principle III)
- All files MUST follow one-class-per-file structure (Principle II)
- Dependencies MUST be managed via `uv` (Principle IV)
- Code reviews (if performed) SHOULD verify constitutional compliance
- NO testing or error-handling requirements for prototype code (Principle I, V)

### Evolution Path

When transitioning from prototype to production:
1. Add testing principles (unit, integration, contract tests)
2. Add error handling and validation requirements
3. Increment MAJOR version to reflect backward-incompatible governance change
4. Update all templates to reflect production requirements

**Version**: 1.0.0 | **Ratified**: 2026-02-13 | **Last Amended**: 2026-02-13
