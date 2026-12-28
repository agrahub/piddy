# Piddy

> A lightweight, zero-dependency C99 PID controller library for Python (PyPI via `ctypes` + pure-Python fallback), embedded C/C++ (PlatformIO & Arduino), and desktop C/C++ (CMake `FetchContent` / drop-in).

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture & Methodology](#architecture--methodology)
- [Technology Stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Documentation](#documentation)
- [Testing & Validation](#testing--validation)
- [Roadmap](#roadmap)
- [License](#license)
- [Contact](#contact)

---

## 1. Overview

**Piddy** (`piddy`) provides a single, portable, mathematically verified discrete PID controller you can prototype with in Python and deploy directly onto C/C++ applications or microcontrollers (ESP32, STM32, Arduino)—with zero runtime dependencies and identical behavior across both languages.

---

## 2. Features

- **Zero-dependency C99 core** (`src/piddy.h`, `src/piddy.c`) with `extern "C"` C++ guards and no OS/hardware headers.
- **Parallel PID formulation** with configurable derivative mode (**derivative-on-measurement** by default, or **derivative-on-error**).
- **First-order low-pass derivative filter** ($\alpha = \frac{\Delta t}{\tau + \Delta t}$ when $\tau > 0$).
- **Conditional integration / clamping anti-windup** and output saturation $[u_{\min}, u_{\max}]$.
- **Per-update PID diagnostics:** Python returns `PIDResult(output, p, i, d)`; C offers `pid_update_with_terms()` while retaining `pid_update()`.
- **Configurable precision macro** (`PIDDY_REAL`, defaulting to `double`; override with `-DPIDDY_REAL=float` for MCUs without double-precision FPUs).
- **Python wheels** bundle the `ctypes` C backend for Windows x64, Linux x64, and macOS universal2 (Intel and Apple Silicon), with a universal pure-Python wheel for unsupported targets.
- **Transparent pure-Python fallback** when no bundled library is available; installing the universal wheel needs no compiler.
- **Four-layer mathematically grounded `pytest` suite** (analytical, plant-in-the-loop, safety invariants, C–Python parity).

---

## 3. Architecture & Methodology

See [`docs/methodology.md`](docs/methodology.md) for the complete discrete equations, low-pass derivative filter derivation, conditional integration rules, and verification methodology.

---

## 4. Technology Stack

| Technology / Tool                 | Version                | Purpose                                    |
| --------------------------------- | ---------------------- | ------------------------------------------ |
| C                                 | ISO C99                | Zero-dependency PID core                   |
| Python                            | `>=3.12` (dev: `3.14`) | `ctypes` wrapper & pure-Python fallback    |
| CMake                             | `>=3.14`               | Desktop C/C++ `FetchContent` support       |
| PlatformIO / Arduino              | Standard metadata      | Embedded library distribution              |
| `uv`, `ruff`, `pyright`, `pytest` | Latest                 | Python workflow, quality checks, and tests |

---

## 5. Prerequisites

- **Python usage:** Python `>=3.12`. Platform wheels include the C backend; the universal wheel uses the pure-Python fallback.
- **C/C++ usage:** Any ISO C99 compiler (`gcc`, `clang`, AVR/ARM GCC, etc.).

---

## 6. Installation

The package metadata targets version **0.3.0**.

### Python (PyPI)

```bash
pip install piddy
```

On a supported platform, the matching wheel loads the C backend from inside the installed `piddy` package. Check the selected backend with `piddy.get_backend_name()`. Unsupported platforms can use the universal wheel and transparently run the pure-Python implementation. Ordinary local builds produce the universal fallback wheel. To build a native wheel locally, set `PIDDY_BUILD_NATIVE=1` before running `uv build --wheel` and make a C compiler available.

### Desktop C/C++ (CMake `FetchContent` or Drop-In)

- Copy `src/piddy.h` and `src/piddy.c` directly into your project, **or**
- Use CMake `FetchContent` pointing to the repository release tag.

### Embedded (PlatformIO / Arduino)

- Install via PlatformIO (`library.json`) or Arduino Library Manager (`library.properties`).

---

## 7. Usage

Python `update()` returns a named four-value tuple. Existing Python callers can access the output with `.output` or index `[0]`.

```python
from piddy import PIDController

pid = PIDController(kp=2.0, ki=0.5, kd=0.1, out_min=-10.0, out_max=10.0)
result = pid.update(setpoint=5.0, measurement=2.0, dt=0.01)
print(result.output, result.p, result.i, result.d)
```

For C, use `pid_update_with_terms()` to receive optional P/I/D output pointers. Existing code can keep calling `pid_update()` to receive only the clamped output.

---

## 8. Project Structure

```text
piddy/
├── src/
│   ├── piddy.h            # Public C99 header (extern "C", PIDDY_REAL)
│   └── piddy.c            # Pure C99 implementation
├── src/piddy/             # ctypes wrapper, fallback, and bundled native library in wheels
├── setup.py               # native library build and wheel tagging
├── MANIFEST.in            # C source and header in source distributions
├── tests/                 # Four-layer mathematically grounded pytest suite
├── docs/                  # PSD, PCS, methodology, and ADRs
├── CMakeLists.txt         # Desktop C/C++ support
├── library.json           # PlatformIO metadata
├── library.properties     # Arduino metadata
├── pyproject.toml         # PyPI packaging & tooling config
├── AGENTS.md
├── SOFTWARE_DEVELOPMENT_GUIDELINES.md
├── LICENSE
└── README.md
```

---

## 9. Documentation

| Document                                                              | Description                                               |
| --------------------------------------------------------------------- | --------------------------------------------------------- |
| [AI Agent Instructions](AGENTS.md)                                    | Instructions and workflows for AI coding agents.          |
| [Software Development Guidelines](SOFTWARE_DEVELOPMENT_GUIDELINES.md) | General software engineering principles.                  |
| [Project Specification](docs/PROJECT_SPECIFICATION.md)                | Requirements, scope, architecture, and verification plan. |
| [Project Coding Standards](docs/PROJECT_CODING_STANDARDS.md)          | C99 and Python coding conventions.                        |
| [Mathematical & Verification Methodology](docs/methodology.md)        | Discrete PID equations and 4-layer test methodology.      |
| [Native Wheel Packaging ADR](docs/adr/0003-python-native-wheel-packaging.md) | Native wheel matrix, loader behavior, and release validation. |
| [Architecture Decision Records](docs/adr/)                            | Significant architectural and technical decisions.        |

---

## 10. Testing & Validation

```bash
uv run ruff format .
uv run ruff check .
uv run pyright .
uv run pytest
```

---

## 11. Roadmap

- [x] **v0.1.0:** C99 core, Python wrapper + fallback, multi-platform metadata, 4-layer `pytest` suite, minimal CI.
- [x] **v0.2.0:** Return output and P/I/D terms from Python updates; add the compatible C terms API.
- [ ] **v0.3.0:** Package and test the C backend in supported Python wheels.
- [ ] **v0.2.2 / v2 (planned):** Optional standalone C test binary (`CTest`) and companion interactive Streamlit PID tuner app.

---

## 12. License

This project is distributed under the [MIT](LICENSE) License.

---

## 13. Contact

**Author:** `<Your Name>` — GitHub / Email / Website _(TBD)_
