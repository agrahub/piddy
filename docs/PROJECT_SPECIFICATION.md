# PROJECT SPECIFICATION DOCUMENT (PSD)

> **Document purpose:** Define the project's purpose, requirements, scope, design, implementation approach, and verification criteria in a centralized document.
>
> **Standard reference:** ISO/IEC/IEEE 29148:2018 — Requirements Engineering.
>
> **Document status:** Approved

---

## Document Control

| Attribute        | Details                            |
| ---------------- | ---------------------------------- |
| Project Name     | Piddy (`piddy`)                    |
| Project ID       | PRJ-005                            |
| Document Version | 1.1.0                              |
| Document Status  | Approved                           |
| Author           | Agra Yuda                          |
| Created Date     | 2026-12-28                         |
| Last Updated     | 2026-12-28                         |
| Project Type     | Library (C99 + Python)             |
| Repository       | `https://github.com/agrahub/piddy` |
| License          | MIT                                |

---

# 1. Project Overview

## 1.1. Project Description

**Piddy** (`piddy`) is a lightweight, zero-dependency C99 PID controller library packaged for both **Python** (via `ctypes` with a transparent pure-Python fallback, distributed on PyPI) and **C/C++** (drop-in 2-file source, CMake `FetchContent` / `add_subdirectory`, PlatformIO Registry, and Arduino Library Manager).

## 1.2. Background & Motivation

Developers who prototype control loops in Python and deploy to C/C++ or microcontrollers (ESP32, STM32, Arduino) frequently maintain separate, ad-hoc PID implementations that lack consistent anti-windup, derivative filtering, or mathematical verification. Meanwhile, C lacks a single universal package manager like PyPI, making small utility distribution unnecessarily complex. Piddy unifies both worlds in one minimal, portable, rigorously tested repository.

## 1.3. Problem Statement

There is a need for a tiny, zero-dependency, mathematically verified PID controller that produces identical deterministic behavior across Python simulations, desktop C/C++ applications, and embedded microcontrollers—without forcing heavy dependencies or complex build systems.

## 1.4. Objectives

- Deliver a standalone, zero-dependency C99 PID core (`src/piddy.h`, `src/piddy.c`) with `extern "C"` C++ compatibility and no OS or hardware headers.
- Provide a Python wrapper (`src/piddy/`) binding a packaged C shared library via `ctypes` with a transparent pure-Python fallback.
- Support PyPI, PlatformIO, Arduino Library Manager, CMake `FetchContent`, and direct 2-file drop-in using minimal metadata files.
- Verify correctness, stability, safety invariants, and C–Python parity with a four-layer mathematically grounded `pytest` suite.

## 1.5. Expected Outcomes

An MIT-licensed, CI-verified `piddy` repository ready for PyPI publication, PlatformIO/Arduino registry submission, and direct CMake/drop-in consumption within the v0.1.0 target window (1–2 days).

---

# 2. Scope & Boundaries

## 2.1. Project Scope

### In Scope (v0.1.0)

- Pure C99 parallel PID core (`src/piddy.h`, `src/piddy.c`) with `extern "C"` guards.
- Configurable derivative mode (`derivative-on-measurement` default; `derivative-on-error` optional).
- First-order low-pass derivative filter ($\tau > 0$ enabled; $\tau \le 0$ bypassed).
- Output saturation clamping $[u_{\min}, u_{\max}]$ and conditional integration anti-windup.
- Configurable numeric precision macro (`PIDDY_REAL`, defaulting to `double`).
- Bumpless `pid_reset()` and safe handling of `dt <= 0` (no `NaN`/`Inf` propagation).
- Python package (`src/piddy/`) with package-relative `ctypes` C binding and pure-Python fallback (`requires-python = ">=3.12"`).
- Multi-platform packaging metadata: `CMakeLists.txt`, `library.json`, `library.properties`, `pyproject.toml`.
- Platform-specific Python wheels bundling the C backend for Windows x64 and Linux x64, plus a universal pure-Python wheel used on macOS and unsupported platforms.
- Four-layer mathematically grounded `pytest` suite.
- Minimal GitHub Actions CI workflow (C compilation + `ruff format`, `ruff check`, `pyright`, `pytest`).

### In Scope (v0.3.0 Python Packaging)

- Build native wheels for Windows x64 and Linux x64.
- Publish a universal pure-Python wheel for macOS and unsupported targets.
- Verify native backend loading and C/Python result parity from installed wheels.

### Out of Scope (v0.1.0)

- Domain-specific plant physics, nonlinear dynamics, or multi-stage mode-switching controllers.
- Hardware-specific peripheral drivers (PWM, ADC, timers, interrupts).
- Web UI / interactive visual tuner (deferred to potential v0.2.2 / v2 companion app).
- Standalone C test binary / CTest (`pytest` only for v0.1.0).
- ConanCenter or vcpkg registry PR submissions.

## 2.2. Intended Users / Stakeholders

| Stakeholder                  | Role                | Expectations / Interests                                                                          |
| ---------------------------- | ------------------- | ------------------------------------------------------------------------------------------------- |
| Project Owner                | Author / Maintainer | Clean, reusable, mathematically verified PID core for simulations and microcontrollers.           |
| Embedded C/C++ Developers    | Consumers           | Zero-dependency, `extern "C"`-safe source usable via PlatformIO, Arduino, CMake, or drop-in copy. |
| Python Developers / Learners | Consumers           | Simple `pip install piddy` / `import piddy` working with or without a C compiler.                 |
| Recruiters / Hiring Managers | Evaluators          | Clean architecture, minimal bloat, multi-platform packaging discipline, and rigorous tests.       |

## 2.3. Use Cases / Applications

- Importing `PIDController` in Python control simulations and test benches.
- Dropping `src/piddy.h` and `src/piddy.c` directly into a C/C++ project or consuming via CMake `FetchContent`.
- Installing `piddy` in PlatformIO or Arduino IDE for ESP32, STM32, and Arduino control loops.

---

# 3. Requirements Specification

## 3.1. Functional Requirements

| ID     | Requirement                                                                                                                                                                                                    | Priority | Verification Method |
| ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- | ------------------- |
| FR-001 | The controller shall compute the discrete parallel PID control output $u_k = K_p e_k + K_i I_k + D_k$ where $e_k = r_k - y_k$.                                                                                 | High     | Test                |
| FR-002 | The controller shall support configurable derivative calculation defaulting to **derivative-on-measurement** ($-\Delta y / \Delta t$) with optional **derivative-on-error** ($\Delta e / \Delta t$).           | High     | Test                |
| FR-003 | The controller shall suppress derivative spike on the first call after `pid_init()` or `pid_reset()`.                                                                                                          | High     | Test                |
| FR-004 | The controller shall apply a first-order low-pass filter to the derivative term with $\alpha = \frac{\Delta t}{\tau + \Delta t}$ when $\tau > 0$, and bypass filtering when $\tau \le 0$.                      | High     | Test                |
| FR-005 | The controller shall clamp the output to $[u_{\min}, u_{\max}]$ and prevent integral windup via conditional integration (freezing the integrator when saturated and $K_i e_k$ drives further into saturation). | High     | Test                |
| FR-006 | The controller shall provide `pid_reset()` to clear integral, previous derivative, previous measurement, previous error, and initialization flag for deterministic repeatability.                              | High     | Test                |
| FR-007 | The controller shall safely handle $\Delta t \le 0$ without dividing by zero, mutating internal state, or propagating `NaN`/`Inf`.                                                                             | High     | Test                |
| FR-008 | The C core shall expose a configurable precision macro `PIDDY_REAL` (defaulting to `double`) via `typedef PIDDY_REAL pid_real_t;`.                                                                             | Medium   | Test / Inspection   |
| FR-009 | The Python package shall expose `PIDController` backed by `ctypes` when the compiled C shared library is available and transparently fall back to a pure-Python implementation otherwise.                      | High     | Test                |
| FR-010 | Each Python update shall return the clamped output and the resulting P, I, and D contributions; the C API shall provide these values through `pid_update_with_terms()` while retaining `pid_update()`. | High     | Test                |
| FR-011 | Platform wheels shall bundle the C shared library inside the installed `piddy` package for Windows x64 and Linux x64; a universal pure-Python wheel shall support macOS and unsupported platforms.          | High     | Installed-wheel CI  |

## 3.2. Non-Functional Requirements

| ID      | Category        | Requirement                                                                                                                                                 | Verification Method |
| ------- | --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- |
| NFR-001 | Portability     | `src/piddy.h` and `src/piddy.c` shall compile cleanly as C99 with zero external, OS, or hardware-specific headers, and include `extern "C"` guards for C++. | Test (CI build)     |
| NFR-002 | Accuracy        | C and pure-Python implementations shall match within `rel_tol=1e-12, abs_tol=1e-12` for `double` (and `1e-5` when compiled with `PIDDY_REAL=float`).        | Test                |
| NFR-003 | Reliability     | Re-running identical input sequences after `reset()` shall produce bit-for-bit identical outputs.                                                           | Test                |
| NFR-004 | Maintainability | Python source and tests shall pass `ruff format`, `ruff check` (88-char line limit), and `pyright` with zero errors.                                        | Test (CI)           |
| NFR-005 | Compatibility   | `pyproject.toml` shall declare `requires-python = ">=3.12"` while developing locally on Python 3.14.                                                        | Inspection          |
| NFR-006 | Budget          | All tooling, hosting, and publishing platforms shall be free and open-source ($0 budget).                                                                   | Review              |

## 3.3. Technical / System Requirements

| ID      | Requirement       | Specification                                                                                                                   |
| ------- | ----------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| SYS-001 | C Standard        | ISO C99 (`-std=c99`), no compiler extensions required.                                                                          |
| SYS-002 | C Symbol Naming   | Struct `pid_ctrl_t`; functions prefixed with `pid_*` (`pid_init`, `pid_update`, `pid_reset`) to avoid POSIX `pid_t` collisions. |
| SYS-003 | Repository Layout | `src/piddy.h` and `src/piddy.c` placed directly in `src/` for Arduino IDE 1.5 format, PlatformIO, and CMake compatibility.      |
| SYS-004 | Python Runtime    | `>=3.12` (local dev on Python 3.14); standard library only (`ctypes`, `math`, `pathlib`, `platform`).                           |

## 3.4. Interface Requirements

- **C API (`src/piddy.h`):** `pid_ctrl_t`, `pid_deriv_mode_t`, `pid_init()`, output-only `pid_update()`, `pid_update_with_terms()` returning output with P/I/D through pointers, and `pid_reset()`.
- **Python API (`src/piddy/`):** `PIDController` class; `update(setpoint, measurement, dt)` returns `PIDResult(output, p, i, d)`; `reset()`.
- **Hardware / Communication interfaces:** N/A (pure computational library).

## 3.5. Data Requirements

All inputs, gains, limits, and outputs are scalar real numbers (`pid_real_t` in C; `float` in Python). No persistent storage, files, or external datasets are used.

---

# 4. Proposed Solution & Design

## 4.1. Solution Overview

A single-source C99 core (`src/piddy.h`, `src/piddy.c`) implements the mathematical specification defined in `docs/methodology.md`. Native Python wheels compile and package the shared library (`piddy.dll`, `libpiddy.so`, or `libpiddy.dylib`) inside the installed `piddy/` package using the wheel's platform library directory; the loader checks that package directory and falls back seamlessly to a mathematically identical pure-Python implementation when the library is unavailable.

## 4.2. System Architecture

```mermaid
flowchart TD
    subgraph Core["C99 Core (Zero Dependencies)"]
        H["src/piddy.h (extern 'C', PIDDY_REAL)"]
        C["src/piddy.c (pid_init, pid_update, pid_reset)"]
        H --> C
    end

    subgraph Packaging["Distribution Metadata"]
        CM["CMakeLists.txt (FetchContent)"]
        PIO["library.json (PlatformIO)"]
        ARD["library.properties (Arduino)"]
    PYP["pyproject.toml + setup.py (PyPI wheels)"]
    end

    subgraph Python["Python Package (src/piddy/)"]
        API["PIDController (__init__.py / pid.py)"]
        CT["ctypes C Backend (.dll / .so)"]
        FB["Pure-Python Fallback"]
        API --> CT
        API -.->|"if shared lib missing"| FB
    end

    Core --> CM
    Core --> PIO
    Core --> ARD
    C --> CT
    PYP --> Python
```

## 4.3. Component Breakdown

| Component       | Description                                                              | Responsibility                                                                                    |
| --------------- | ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| `src/piddy.h`   | Public C99 header                                                        | Declares `pid_real_t`, `pid_deriv_mode_t`, `pid_ctrl_t`, and public API with `extern "C"` guards. |
| `src/piddy.c`   | C99 implementation                                                       | Implements discrete parallel PID update, derivative filtering, clamping anti-windup, and reset.   |
| `src/piddy/`    | Python package                                                           | Exposes `PIDController` with package-relative `ctypes` binding and pure-Python fallback.          |
| `setup.py`      | Python build configuration                                               | Compiles and packages the C shared library for platform wheels; supports universal pure wheel.    |
| `tests/`        | `pytest` suite                                                           | Executes all four mathematically grounded verification layers.                                    |
| Metadata files  | `CMakeLists.txt`, `library.json`, `library.properties`, `pyproject.toml` | Enable zero-bloat distribution across desktop C/C++, embedded, and Python ecosystems.             |

## 4.4. Workflow / Operational Flow

On each sample step:

1. Validate $\Delta t > 0$ (if invalid, return safe output without mutating state).
2. Compute tracking error $e_k = r_k - y_k$ and proportional term $P_k = K_p e_k$.
3. Compute raw derivative (on measurement or error; `0` on first call after init/reset) and apply optional low-pass filter ($\alpha = \frac{\Delta t}{\tau + \Delta t}$).
4. Compute candidate integral $I_{\text{cand}} = I_{k-1} + e_k \Delta t$ and candidate output $u_{\text{cand}}$.
5. Clamp output $u_k = \operatorname{clamp}(u_{\text{cand}}, u_{\min}, u_{\max})$ and update $I_k$ only per conditional integration rules.
6. Store `prev_measurement`, `prev_error`, `prev_deriv`, and set `initialized = true`.

## 4.5. Design Decisions

| ID     | Decision                                         | Rationale                                                                                | Alternatives Considered                           |
| ------ | ------------------------------------------------ | ---------------------------------------------------------------------------------------- | ------------------------------------------------- |
| DD-001 | Parallel PID form                                | Independent $K_p, K_i, K_d$ gains simplify analytical tests and tuning.                  | Ideal/standard form (couples $K_p$ into I and D). |
| DD-002 | Derivative-on-measurement default (configurable) | Prevents derivative kick on setpoint jumps while still allowing derivative-on-error.     | Error-only derivative.                            |
| DD-003 | Conditional integration anti-windup              | Zero extra tuning parameters; deterministic, immediate sign-reversal recovery.           | Back-calculation (adds $T_t$ parameter).          |
| DD-004 | `PIDDY_REAL` macro defaulting to `double`        | Bit-accurate parity with Python `float` while allowing `-DPIDDY_REAL=float` on MCUs.     | `double`-only or `float`-only.                    |
| DD-005 | `src/piddy.h` + `pid_ctrl_t` / `pid_*`           | Avoids `pid.h` filename collisions and POSIX `pid_t` symbol collisions.                  | `pid.h` / `piddy_*`.                              |
| DD-006 | `ctypes` + pure-Python fallback                  | Guarantees compiler-free `pip install piddy` and provides a true C–Python parity target. | Compiled-C-only.                                  |
| DD-007 | Return PID terms per update                      | Makes output diagnostics available; C output-only API remains compatible.               | Separate term getters or replacing `pid_update()`. |

See `docs/adr/0001-core-pid-math-api-packaging.md` for the initial architecture and `docs/adr/0002-return-pid-terms.md` for the update result API.

---

# 5. Technology Stack & Resources

## 5.1. Software & Development Tools

| Technology / Tool     | Version                      | Purpose                                                     |
| --------------------- | ---------------------------- | ----------------------------------------------------------- |
| C                     | ISO C99                      | Zero-dependency core implementation.                        |
| `gcc` / MSVC / Clang | Platform toolchain              | Compiling `src/piddy.c` into Python platform wheels.        |
| `cibuildwheel`        | Latest                          | Building and testing supported platform wheels in CI.       |
| Python                | `>=3.12` (local dev: `3.14`) | Wrapper, fallback, packaging, and test execution.           |
| `uv`                  | Latest                       | Python environment, dependency management, build & publish. |
| `ruff`                | Latest                       | Formatting and linting (88-char line limit).                |
| `pyright`             | Latest                       | Static type checking for Python.                            |
| `pytest`              | Latest                       | Four-layer mathematically grounded test suite.              |
| CMake                 | `>=3.14`                     | Desktop C/C++ `FetchContent` / `add_subdirectory` support.  |
| GitHub Actions        | N/A                          | C build, Python quality checks, and native wheel matrix CI.  |

## 5.2. Hardware / Physical Components

Personal Windows laptop (Intel Core i7-8750H, 24 GB RAM, GTX 1050). ESP32, Arduino, STM32 Blue Pill & Black Pill boards are owned for optional future hardware validation (out of scope for v0.1.0).

## 5.3. Datasets / External Resources

N/A — no external datasets or runtime APIs required.

## 5.4. Development Environment

Windows 10/11 with VSCode / Google Antigravity, Python 3.14 via `uv`, and MinGW `gcc`.

---

# 6. Implementation Plan

## 6.1. Development Methodology

Iterative, test-driven solo development targeting v0.1.0 in 1–2 days.

## 6.2. Development Phases

| Phase             | Description                                                 | Deliverable                     | Status      |
| ----------------- | ----------------------------------------------------------- | ------------------------------- | ----------- |
| 1. Initialization | Docs, repo structure, metadata files, CI skeleton           | Approved docs + scaffolded repo | In Progress |
| 2. C99 Core       | Implement `src/piddy.h` and `src/piddy.c` + build script    | Compilable `.dll` / `.so`       | Not Started |
| 3. Python Wrapper | Implement `src/piddy/` (`ctypes` + pure-Python fallback) | Importable `piddy` package      | Not Started |
| 4. Verification   | Implement 4-layer `pytest` suite & verify CI green          | Passing tests + parity verified | Not Started |
| 5. Release        | Validate `uv build` & `pio pkg pack`, publish v0.1.0        | PyPI + GitHub Release           | Not Started |

## 6.3. Implementation Details

All discrete equations, filter formulas, anti-windup rules, and safety invariants are specified in `docs/methodology.md`.

## 6.4. Project Structure

```text
piddy/
├── src/
│   ├── piddy.h
│   └── piddy.c
├── python/
│   └── piddy/
│       ├── __init__.py
│       └── pid.py
├── tests/
│   └── test_pid.py
├── docs/
│   ├── PROJECT_SPECIFICATION.md
│   ├── PROJECT_CODING_STANDARDS.md
│   ├── methodology.md
│   └── adr/
│       └── 0001-core-pid-math-api-packaging.md
├── .github/
│   └── workflows/
│       └── ci.yml
├── CMakeLists.txt
├── library.json
├── library.properties
├── pyproject.toml
├── AGENTS.md
├── SOFTWARE_DEVELOPMENT_GUIDELINES.md
├── LICENSE
└── README.md
```

---

# 7. Verification & Validation

## 7.1. Verification Strategy

Automated four-layer verification executed via `pytest` (both locally and in GitHub Actions CI), preceded by C compilation, `ruff format`, `ruff check`, and `pyright`.

## 7.2. Test Plan

| Test ID | Requirement ID  | Test Description                                                                  | Expected Result                                                                           | Status  |
| ------- | --------------- | --------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | ------- |
| TST-001 | FR-001          | Closed-form pure P step, pure I constant error, and pure D ramp                   | Matches exact hand-calculated outputs within `1e-12`                                      | Pending |
| TST-002 | FR-002, FR-003  | Derivative-on-measurement vs. derivative-on-error on setpoint jump and first step | Zero kick on measurement mode; zero spike on first call                                   | Pending |
| TST-003 | FR-004          | Step response of 1st-order low-pass derivative filter with $\tau > 0$             | Decays geometrically per $\alpha = \frac{\Delta t}{\tau + \Delta t}$                      | Pending |
| TST-004 | FR-005          | Sustained saturation followed by error sign reversal                              | Integrator freezes while saturated; immediate recovery on reversal                        | Pending |
| TST-005 | FR-006          | Run sequence, call `reset()`, re-run identical sequence                           | Bit-for-bit identical output                                                              | Pending |
| TST-006 | FR-007          | Pass `dt = 0`, `dt = -0.01`, and zero gains                                       | No division by zero, `NaN`, or `Inf` propagation                                          | Pending |
| TST-007 | FR-001..FR-005  | Plant-in-the-loop (1st-order RC/thermal & 2nd-order mass-spring-damper)           | Zero steady-state error with $K_i>0$; higher $K_d$ lowers overshoot; disturbance rejected | Pending |
| TST-008 | FR-009, NFR-002 | Run Layers 1–3 on both compiled C (`ctypes`) and pure-Python fallback             | `math.isclose(c_out, py_out, rel_tol=1e-12, abs_tol=1e-12)`                               | Pending |
| TST-009 | FR-011          | Install built native wheels and check backend availability and parity              | Windows/Linux backend loads; output and P/I/D match fallback at `1e-12`                  | Pending |
| TST-010 | FR-011          | Install universal wheel and check fallback behavior                                | Universal wheel installs and reports `Pure Python`, including on macOS                   | Pending |

## 7.3. Validation Criteria

All requirements pass automated tests; `piddy` builds cleanly via `uv build` and compiles cleanly as C99 with zero warnings under `-Wall -Wextra`.

## 7.4. Performance Evaluation

C–Python parity tolerance: `1e-12` (`double`), `1e-5` (`float`). Static quality: 0 errors from `ruff` and `pyright`.

## 7.5. Requirements Traceability

| Requirement ID | Design / Component        | Implementation Reference             | Test ID                   |
| -------------- | ------------------------- | ------------------------------------ | ------------------------- |
| FR-001         | Core PID law              | `src/piddy.c`, `src/piddy/pid.py`   | TST-001, TST-007, TST-008 |
| FR-002         | Derivative mode           | `src/piddy.h`, `src/piddy.c`         | TST-002, TST-008          |
| FR-003         | Init/reset guard          | `src/piddy.c`                        | TST-002, TST-005          |
| FR-004         | Low-pass filter           | `src/piddy.c`                        | TST-003, TST-008          |
| FR-005         | Clamping anti-windup      | `src/piddy.c`                        | TST-004, TST-008          |
| FR-006         | Bumpless reset            | `src/piddy.c`                        | TST-005                   |
| FR-007         | Safe `dt <= 0`            | `src/piddy.c`                        | TST-006                   |
| FR-008         | `PIDDY_REAL` macro        | `src/piddy.h`                        | TST-008                   |
| FR-009         | Python wrapper + fallback | `src/piddy/pid.py`                   | TST-008                   |
| FR-011         | Native wheel packaging    | `setup.py`, CI and release workflows | TST-009, TST-010          |

---

# 8. Risks, Assumptions & Constraints

## 8.1. Assumptions

- `piddy` package name is available on PyPI (fallback suffix `piddy-ctrl` if claimed).
- GitHub Actions `ubuntu-latest` provides `gcc` and `uv` for automated CI verification.

## 8.2. Constraints

- $0 budget (free and open-source tools/hosting only).
- Solo developer, 1–2 day target for v0.1.0.
- Keep C packaging minimal (no ConanCenter/vcpkg PR maintenance in v0.1.0).

## 8.3. Dependencies

- Runtime: None (C99 standard headers only; Python standard library only).
- Dev/CI: `uv`, `ruff`, `pyright`, `pytest`, `gcc`, CMake (optional for CMake consumers).

## 8.4. Risk Assessment

| ID      | Risk                                                  | Probability | Impact | Mitigation Strategy                                                                               |
| ------- | ----------------------------------------------------- | ----------- | ------ | ------------------------------------------------------------------------------------------------- |
| RSK-001 | `piddy` name already claimed on PyPI                  | Medium      | Low    | Check availability before publish; fallback to `piddy-ctrl` on PyPI while keeping `import piddy`. |
| RSK-002 | Divergent behavior between C and pure-Python fallback | Low         | High   | Enforce TST-008 parity test (`1e-12` tolerance) in CI on every commit.                            |
| RSK-003 | Missing C compiler on end-user Python machines        | Medium      | Low    | Ship transparent pure-Python fallback so `pip install piddy` always works.                        |

---

# 9. Results & Evaluation

_To be completed after v0.1.0 implementation and verification._

---

# 10. Limitations & Future Improvements

## 10.1. Current Limitations

- v0.1.0 provides unit-tested software verification only; physical MCU timing/FPU benchmarks are deferred.
- No standalone CTest binary in v0.1.0 (`pytest` is the single test runner).

## 10.2. Future Improvements

- Interactive Streamlit PID tuner companion app (v0.2.2 / v2).
- Optional standalone C test binary (`tests/test_piddy.c` + CTest).
- ConanCenter / vcpkg packaging if desktop C/C++ adoption grows.

---

# 11. References & Supporting Materials

## 11.1. References

1. ISO/IEC/IEEE 29148:2018 — Systems and software engineering — Life cycle processes — Requirements engineering.
2. Åström, K. J., & Hägglund, T. — _Advanced PID Control_.

## 11.2. Supporting Documents

- `docs/methodology.md` — Mathematical & verification methodology.
- `docs/PROJECT_CODING_STANDARDS.md` — Coding conventions.
- `docs/adr/0001-core-pid-math-api-packaging.md` — Core architecture decisions.
- `docs/adr/0003-python-native-wheel-packaging.md` — Native wheel packaging decision.

## 11.3. Glossary & Abbreviations

| Term            | Definition                                                                        |
| --------------- | --------------------------------------------------------------------------------- |
| PID             | Proportional–Integral–Derivative controller                                       |
| Anti-windup     | Mechanism preventing unbounded integrator accumulation during actuator saturation |
| Derivative kick | Large transient spike caused by differentiating a step change in setpoint         |

---

# 12. Document Revision History

| Version | Date       | Author        | Description of Changes |
| ------- | ---------- | ------------- | ---------------------- |
| 1.0.0   | 2026-12-28 | Project Owner | Initial draft          |
| 1.1.0   | 2026-12-28 | Project Owner | Added platform wheel packaging requirement and validation. |
| 1.2.0   | 2026-12-28 | Project Owner | Set the native wheel release target to v0.3.0. |
| 1.3.0   | 2026-12-28 | Project Owner | Consolidated macOS builds into one universal2 wheel job. |
| 1.4.0   | 2026-12-28 | Project Owner | Dropped the macOS native wheel; macOS uses the universal fallback. |

---

**END OF DOCUMENT**
