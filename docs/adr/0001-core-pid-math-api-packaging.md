# ARCHITECTURE DECISION RECORD (ADR)

> **Document purpose:** Record, explain, and preserve significant architectural and technical decisions made during a project's lifecycle.
>
> **Reference:** Michael Nygard's Architecture Decision Record (ADR) format.
>
> **ADR Status:** Accepted

---

## Document Control

| Attribute      | Details                                                     |
| -------------- | ----------------------------------------------------------- |
| ADR ID         | ADR-0001                                                    |
| Project ID     | PRJ-005                                                     |
| Project Name   | Piddy (`piddy`)                                             |
| Decision Title | Core PID Math, C99 API Naming, and Multi-Platform Packaging |
| ADR Version    | 1.0.0                                                       |
| Status         | Accepted                                                    |
| Author         | Agra Yuda                                                   |
| Created Date   | 2026-12-28                                                  |
| Last Updated   | 2026-12-28                                                  |
| Supersedes     | N/A                                                         |
| Superseded By  | N/A                                                         |
| Related ADRs   | N/A                                                         |

---

# 1. Context & Problem Statement

## 1.1. Background

**Piddy** (`piddy`) is a lightweight, zero-dependency C99 PID controller library designed to be consumed across **Python** (PyPI via `ctypes` + pure-Python fallback), **embedded C/C++** (PlatformIO Registry and Arduino Library Manager), and **desktop C/C++** (CMake `FetchContent` / `add_subdirectory` and direct 2-file drop-in).

## 1.2. Problem Statement

Before implementing the core library, we needed to lock down:

1. The exact discrete PID mathematical formulation (form, derivative mode, filtering, anti-windup).
2. Numeric precision across desktop Python (`double`) and resource-constrained microcontrollers (`float`).
3. A collision-free C file layout and symbol naming convention compatible with POSIX, C++, Arduino IDE 1.5, PlatformIO, and CMake.
4. A Python distribution strategy that works seamlessly even when a user does not have a C compiler installed.

## 1.3. Decision Drivers

- **Zero runtime dependencies:** Must require only standard C99 headers in C and the Python standard library in Python.
- **Cross-platform portability:** Must compile cleanly across Windows (MinGW `gcc`), Linux (`gcc`), and microcontroller toolchains (ESP32, STM32, Arduino).
- **Mathematical verifiability:** Every term must map directly to closed-form analytical tests and exact C–Python parity checks.
- **Simplicity & minimal metadata:** Avoid complex build systems or Conan/vcpkg maintenance overhead for v0.1.0.

---

# 2. Decision

## 2.1. Proposed / Selected Decision

We will adopt the following core design for **Piddy** v0.1.0:

1. **Parallel PID Form:** Compute $u_k = K_p e_k + K_i I_k + D_k$ where $e_k = r_k - y_k$.
2. **Configurable Derivative Mode:** Default to **derivative-on-measurement** ($-\Delta y / \Delta t$) to eliminate derivative kick on setpoint jumps, with an enum flag for **derivative-on-error** ($\Delta e / \Delta t$). Apply a 1st-order low-pass filter ($\alpha = \frac{\Delta t}{\tau + \Delta t}$) when $\tau > 0$ (bypassed when $\tau \le 0$).
3. **Conditional Integration Anti-Windup:** Clamp output to $[u_{\min}, u_{\max}]$ and freeze the integrator whenever saturated and $K_i e_k$ drives further into saturation.
4. **Configurable Precision Macro:** Define `#ifndef PIDDY_REAL` / `#define PIDDY_REAL double` and `typedef PIDDY_REAL pid_real_t;` so desktop/Python gets `double` precision while embedded users can pass `-DPIDDY_REAL=float`.
5. **C Layout & Symbol Naming:** Place `piddy.h` and `piddy.c` directly in `src/` with `extern "C"` guards. Use `pid_ctrl_t` for the state struct and `pid_*` for public functions (`pid_init`, `pid_update`, `pid_reset`).
6. **Python Wrapper & Fallback:** Bind the compiled C shared library via `ctypes` and ship a mathematically identical pure-Python fallback inside `python/piddy/`.

## 2.2. Decision Rationale

- **Parallel form** keeps $K_p$, $K_i$, and $K_d$ independent, making closed-form analytical verification straightforward.
- **Derivative-on-measurement** prevents dangerous actuator spikes on real hardware during setpoint step changes, while remaining configurable for textbook comparisons.
- **Conditional integration** requires zero extra tuning parameters compared to back-calculation and responds immediately upon error sign reversal.
- **`PIDDY_REAL`** gives exact parity with Python's 64-bit `float` (`double`) by default without penalizing MCUs that lack double-precision FPUs (e.g., Cortex-M3 / STM32 Blue Pill).
- **`src/piddy.h` + `pid_ctrl_t` / `pid_*`** avoids both `pid.h` filename collisions and POSIX `pid_t` symbol collisions on Linux/macOS while keeping function calls concise.
- **Pure-Python fallback** ensures `pip install piddy` always works without a C compiler and enables true cross-language parity testing (`math.isclose`).

## 2.3. Alternatives Considered

| Alternative                                                    | Advantages                                                                            | Disadvantages                                                         | Reason for Selection / Rejection                                                    |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------- | --------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| **Parallel + deriv-on-meas default + clamping + `PIDDY_REAL`** | Independent gains, safe on hardware, zero extra anti-windup parameters, MCU-friendly. | Requires documenting derivative mode flag and macro.                  | **Selected** — best balance of simplicity, safety, and portability.                 |
| **Ideal (standard) PID form**                                  | Common in industrial process control.                                                 | Couples $K_p$ into I and D; prevents zeroing $K_p$ independently.     | **Rejected** — complicates analytical tests and tuning.                             |
| **Back-calculation anti-windup**                               | Smooth recovery on some nonlinear plants.                                             | Adds an extra tuning parameter ($T_t$).                               | **Rejected** — unnecessary complexity for v0.1.0.                                   |
| **Use `piddy_*` prefix everywhere**                            | Zero collision risk in any codebase.                                                  | Verbose to type on every call.                                        | **Rejected** — `pid_*` with `pid_ctrl_t` is cleaner and still avoids POSIX `pid_t`. |
| **Compiled C required only (no Python fallback)**              | Single implementation to maintain.                                                    | Fails to run when no prebuilt wheel/compiler exists on user machines. | **Rejected** — hurts PyPI usability and removes the C–Python parity target.         |

## 2.4. Supporting Evidence

- Standard C99 (`-std=c99 -Wall -Wextra -Wpedantic`) with zero dynamic allocation and zero OS headers compiles identically across desktop GCC/MinGW and embedded toolchains.
- Placing `piddy.h` and `piddy.c` in `src/` satisfies Arduino IDE 1.5 format, PlatformIO, and CMake `FetchContent` simultaneously without duplicating files.

---

# 3. Consequences

## 3.1. Positive Consequences

- Zero runtime dependencies across C and Python.
- Identical mathematical behavior verified across C99 and pure Python (`1e-12` for `double`, `1e-5` for `float`).
- Clean, one-line integration for desktop C/C++, embedded (PlatformIO/Arduino), and Python (PyPI).
- Compiler-free installation experience for Python users.

## 3.2. Negative Consequences / Trade-offs

- Two implementations (`src/piddy.c` and the pure-Python fallback in `python/piddy/pid.py`) must be kept mathematically synchronized.
- End users who need single-precision `float` in C must define `-DPIDDY_REAL=float` at compile time.

## 3.3. Risks & Mitigations

| Risk                                                    | Potential Impact                                         | Mitigation Strategy                                                                                       |
| ------------------------------------------------------- | -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Behavioral drift between C99 and pure-Python fallback   | Inconsistent control output depending on active backend. | Enforce Layer 4 C–Python parity tests in `pytest` and GitHub Actions CI (`1e-12` tolerance for `double`). |
| Missing C compiler on user machines                     | Cannot compile `.dll` / `.so` locally.                   | Transparently fall back to the pure-Python `PIDController` implementation.                                |
| Windows vs. Linux shared-library symbol export mismatch | `.dll` fails to export `pid_*` symbols on Windows.       | Guard public exports with `#ifdef _WIN32` / `__declspec(dllexport)` when building a shared library.       |

## 3.4. Impact on Existing Components

N/A — greenfield decision defining the initial v0.1.0 architecture of `piddy`.

---

# 4. Implementation Considerations

## 4.1. Implementation Approach

1. Implement `src/piddy.h` and `src/piddy.c` in strict C99 (`-std=c99 -Wall -Wextra -Wpedantic`, zero heap allocation, safe `NULL` and `dt <= 0` guards).
2. Implement `python/piddy/pid.py` with `ctypes` binding (`argtypes`, `restype`, `ctypes.Structure`) and automatic pure-Python fallback.
3. Add minimal packaging metadata (`CMakeLists.txt`, `library.json`, `library.properties`, `pyproject.toml`).
4. Verify with the four-layer `pytest` suite and minimal GitHub Actions CI workflow.

## 4.2. Affected Components

| Component                    | Expected Changes                                                                  |
| ---------------------------- | --------------------------------------------------------------------------------- |
| `src/piddy.h`, `src/piddy.c` | C99 PID core, `PIDDY_REAL` macro, `extern "C"` guards, `pid_ctrl_t`, `pid_*` API. |
| `python/piddy/`              | `PIDController` facade (`ctypes` backend + pure-Python fallback).                 |
| `tests/test_pid.py`          | Four-layer mathematically grounded verification suite including C–Python parity.  |
| Packaging metadata           | `CMakeLists.txt`, `library.json`, `library.properties`, `pyproject.toml`.         |

## 4.3. Dependencies & Requirements

- Runtime: None (C99 standard headers only; Python `>=3.12` standard library only).
- Build/Dev: `gcc` (optional for Python users; required to compile the C shared library), `uv`, `ruff`, `pyright`, `pytest`.

## 4.4. Migration / Transition Plan

N/A — greenfield project decision adopted prior to implementation.

---

# 5. Validation & Review

## 5.1. Validation Criteria

- `src/piddy.c` compiles cleanly with `-std=c99 -Wall -Wextra -Wpedantic` (both default `double` and `-DPIDDY_REAL=float`).
- C and pure-Python implementations agree within `rel_tol=1e-12, abs_tol=1e-12` (`double`) or `1e-5` (`float`).
- All four `pytest` layers, `ruff format`, `ruff check`, and `pyright` pass in CI.

## 5.2. Verification Method

- Automated `pytest` suite (`tests/test_pid.py`) executed locally and in GitHub Actions CI.
- `uv build` and `pio pkg pack` validation prior to v0.1.0 release.

## 5.3. Review Conditions

Revisit this decision if:

- Back-calculation anti-windup or ideal-form PID is requested by real-world consumers.
- Desktop C/C++ adoption warrants publishing to ConanCenter or vcpkg.
- A standalone C test binary (`CTest`) is needed for environments without Python.

---

# 6. References & Related Materials

## 6.1. References

1. Michael Nygard, _Documenting Architecture Decisions_ (ADR format).
2. ISO/IEC 9899:1999 (C99 standard).
3. Åström, K. J., & Hägglund, T., _Advanced PID Control_.

## 6.2. Related Project Documents

| Document                 | Reference                          | Relationship                                                               |
| ------------------------ | ---------------------------------- | -------------------------------------------------------------------------- |
| Project Specification    | `docs/PROJECT_SPECIFICATION.md`    | Documents `FR-001`–`FR-009`, `NFR-001`–`NFR-006`, and `DD-001`–`DD-006`.   |
| Project Coding Standards | `docs/PROJECT_CODING_STANDARDS.md` | Defines C99, `ctypes`, naming, and `pytest` conventions.                   |
| Mathematical Methodology | `docs/piddy_methodology.md`        | Authoritative discrete PID equations and 4-layer verification methodology. |

---

# 7. Revision History

| Version | Date       | Author        | Description of Changes                        |
| ------- | ---------- | ------------- | --------------------------------------------- |
| 1.0.0   | 2026-12-28 | Project Owner | Rewritten to match full project ADR template. |

---

**END OF DOCUMENT**
