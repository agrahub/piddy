# PROJECT CODING STANDARDS

## 1. Document Control

| Field            | Description              |
| ---------------- | ------------------------ |
| Document Name    | Project Coding Standards |
| Project Name     | Piddy (`piddy`)          |
| Document Version | 1.1.0                    |
| Status           | Approved                 |
| Last Updated     | 2026-12-28               |
| Maintained By    | Agra Yuda                |

## 2. Purpose and Scope

### 2.1 Purpose

Defines the programming conventions, formatting rules, and code quality standards for the `piddy` C99 core, Python wrapper, and `pytest` verification suite.

### 2.2 Applicability

Applies to:

- C99 source and header files (`src/piddy.h`, `src/piddy.c`).
- Python package code (`src/piddy/`).
- Tests (`tests/`).
- Build and CI configuration files.

### 2.3 Relationship with Other Documents

| Document                             | Responsibility                                  |
| ------------------------------------ | ----------------------------------------------- |
| `AGENTS.md`                          | Instructions and workflow for AI coding agents. |
| `SOFTWARE_DEVELOPMENT_GUIDELINES.md` | General software engineering principles.        |
| `docs/PROJECT_SPECIFICATION.md`      | Project requirements and specifications.        |
| `README.md`                          | Project overview, setup, and usage.             |
| `docs/adr/`                          | Architectural and technical decision records.   |

## 3. General Coding Conventions

### 3.1 Naming Conventions

| Element                      | Convention                    | Example                                        |
| ---------------------------- | ----------------------------- | ---------------------------------------------- |
| C Struct / Types             | `snake_case` with `_t` suffix | `pid_ctrl_t`, `pid_real_t`, `pid_deriv_mode_t` |
| C Functions                  | `pid_` prefix + `snake_case`  | `pid_init()`, `pid_update_with_terms()`, `pid_reset()` |
| C Macros / Enum Values       | `UPPER_SNAKE_CASE`            | `PIDDY_REAL`, `PID_DERIV_MEASUREMENT`          |
| Python Classes               | `PascalCase`                  | `PIDController`                                |
| Python Functions / Variables | `snake_case`                  | `update()`, `prev_measurement`                 |
| Python Constants             | `UPPER_SNAKE_CASE`            | `DEFAULT_TAU`                                  |
| Modules / Files              | `snake_case`                  | `piddy.h`, `piddy.c`, `pid.py`, `test_pid.py`  |

### 3.2 Formatting and Style

- **Indentation:** 4 spaces (both C and Python).
- **Maximum line length:** 88 characters (enforced in Python via `ruff`).
- **Quote style (Python):** Double quotes (managed by `ruff format`).
- **Trailing commas / Imports (Python):** Managed by `ruff format` and `ruff check`.

### 3.3 Comments and Documentation

- Document public C functions/structs and public Python classes/methods concisely (inputs, units, edge-case behavior).
- Explain non-obvious mathematical choices (e.g., derivative-on-measurement sign, anti-windup condition) rather than restating code.

## 4. Language-Specific Standards

### 4.1 C (ISO C99)

**Version and Compatibility**

- Required standard: ISO C99 (`-std=c99`).
- Compatibility: Must compile cleanly under both `gcc` (MinGW on Windows, native on Linux) and C++ compilers via `#ifdef __cplusplus extern "C" { #endif`.

**Coding Conventions**

- Zero external, OS, or hardware-specific headers; include only standard C99 headers (`<stdbool.h>`, `<stddef.h>`, etc. as needed).
- Use `pid_real_t` (backed by `PIDDY_REAL`, defaulting to `double`) for all floating-point state and parameters.
- Guard `pid_update()` and `pid_update_with_terms()` against `NULL` pointers and `dt <= 0`.
- Keep Python `PIDResult` output order as `(output, p, i, d)` across C and fallback backends.

**Code Quality Tools**

- Compiler warnings: `-Wall -Wextra -Wpedantic`.

### 4.2 Python

**Version and Compatibility**

- Package compatibility: `requires-python = ">=3.12"` (developed locally on Python 3.14).

**Coding Conventions**

- Use full type annotations across public APIs and test helpers so `pyright` passes cleanly.
- Use standard library only (`ctypes`, `math`, `pathlib`, `platform`, `enum`).
- Keep the pure-Python fallback mathematically identical to `src/piddy.c`.

**Code Quality Tools & Mandatory CI Order**

1. `uv run ruff format .`
2. `uv run ruff check .`
3. `uv run pyright .`
4. `uv run pytest`

Configuration lives in `pyproject.toml`.

## 5. Framework and Library Conventions

### 5.1 `ctypes` Binding

- Explicitly define `.argtypes` and `.restype` for every bound C function.
- Structure `ctypes.Structure` `_fields_` to match `pid_ctrl_t` field order and types exactly.
- Search for the shared library relative to the installed `piddy` package and fall back gracefully when it is not present.
- Native wheels bundle the library inside the package directory; the universal wheel remains usable without a compiler.

## 6. Code Organization and Dependency Conventions

- Keep both `piddy.h` and `piddy.c` directly in `src/` (required for Arduino IDE 1.5 format, PlatformIO, and CMake).
- Zero runtime dependencies in both C and Python.
- Do not introduce external numerical libraries (`numpy`, `scipy`, etc.).

## 7. Error Handling and Logging Conventions

- No `printf` or logging calls inside `src/piddy.c` (embedded-safe, zero I/O).
- Handle invalid `dt <= 0` deterministically without mutating controller state or returning `NaN`/`Inf`.
- In Python, raise explicit `ValueError` for invalid constructor parameters (e.g., `out_min > out_max`).

## 8. Testing Code Conventions

- Place tests in `tests/` following `test_*.py` naming (`tests/test_pid.py`).
- Organize tests clearly across the four verification layers defined in `docs/methodology.md`:
  1. Closed-form analytical checks.
  2. Plant-in-the-loop stability checks.
  3. Edge cases and safety invariants.
  4. C–Python parity checks (`math.isclose`).
- Keep tests deterministic and independent of external files or network access.

## 9. Project-Specific Implementation Restrictions

- Do not use the type name `pid_t` (collides with POSIX `<sys/types.h>`).
- Do not add hardware-specific headers (`Arduino.h`, `stm32*.h`, etc.) to `src/piddy.h` or `src/piddy.c`.
- Do not suppress `ruff` or `pyright` warnings without a brief inline justification.

## 10. Exceptions and Deviations

- Any deviation from these standards must be justified in the relevant PR/commit message or recorded in an ADR if architecturally significant.

## 11. References and Supporting Materials

| Reference                                 | Description                                                        |
| ----------------------------------------- | ------------------------------------------------------------------ |
| `pyproject.toml`                          | Authoritative `uv`, `ruff`, `pyright`, and `pytest` configuration. |
| `setup.py`                                | Compiles and packages the C shared library for native wheels.      |
| `docs/methodology.md`                     | Mathematical formulation and four-layer verification definitions.  |
| `docs/adr/0001-core-pid-math-api-packaging.md` | Rationale for C99 API, `PIDDY_REAL`, and initial packaging choices. |
| `docs/adr/0003-python-native-wheel-packaging.md` | Rationale for Python native wheels and fallback distribution.      |

## 12. Document Revision History

| Version | Date       | Changes          | Author        |
| ------- | ---------- | ---------------- | ------------- |
| 1.0.0   | 2026-12-28 | Initial document | Project Owner |
| 1.1.0   | 2026-12-28 | Documented native wheel and loader standards | Project Owner |
