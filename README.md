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
- **Configurable precision macro** (`PIDDY_REAL`, defaulting to `double`; override with `-DPIDDY_REAL=float` for MCUs without double-precision FPUs).
- **Python wrapper** using `ctypes` with a **transparent pure-Python fallback** (no compiler required to install).
- **Four-layer mathematically grounded `pytest` suite** (analytical, plant-in-the-loop, safety invariants, C–Python parity).

---

## 3. Architecture & Methodology

See [`docs/piddy_methodology.md`](docs/piddy_methodology.md) for the complete discrete equations, low-pass derivative filter derivation, conditional integration rules, and verification methodology.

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

- **Python usage:** Python `>=3.12` (optional `gcc` if compiling the C shared library locally).
- **C/C++ usage:** Any ISO C99 compiler (`gcc`, `clang`, AVR/ARM GCC, etc.).

---

## 6. Installation

> _Note: Installation commands below are placeholders pending the v0.1.0 release._

### Python (PyPI)

```bash
pip install piddy
```

### Desktop C/C++ (CMake `FetchContent` or Drop-In)

- Copy `src/piddy.h` and `src/piddy.c` directly into your project, **or**
- Use CMake `FetchContent` pointing to the repository release tag _(snippet to be finalized at v0.1.0 release)_.

### Embedded (PlatformIO / Arduino)

- Install via PlatformIO (`library.json`) or Arduino Library Manager (`library.properties`) _(registry links pending v0.1.0 release)_.

---

## 7. Usage

> _Usage examples will be finalized once `src/piddy.h` and `python/piddy/` are implemented in v0.1.0._

---

## 8. Project Structure

```text
piddy/
├── src/
│   ├── piddy.h            # Public C99 header (extern "C", PIDDY_REAL)
│   └── piddy.c            # Pure C99 implementation
├── python/
│   └── piddy/             # ctypes wrapper + pure-Python fallback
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
| [Mathematical & Verification Methodology](docs/piddy_methodology.md)  | Discrete PID equations and 4-layer test methodology.      |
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

- [ ] **v0.1.0:** C99 core, Python wrapper + fallback, multi-platform metadata, 4-layer `pytest` suite, minimal CI, PyPI publish.
- [ ] **v0.2.0 / v2 (planned):** Optional standalone C test binary (`CTest`) and companion interactive Streamlit PID tuner app.

---

## 12. License

This project is distributed under the [MIT](LICENSE) License.

---

## 13. Contact

**Author:** `<Your Name>` — GitHub / Email / Website _(TBD)_
