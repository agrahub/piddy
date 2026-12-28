# ARCHITECTURE DECISION RECORD (ADR)

> **Document purpose:** Record, explain, and preserve significant architectural and technical decisions made during a project's lifecycle.
>
> **Reference:** Michael Nygard's Architecture Decision Record (ADR) format.
>
> **ADR Status:** Accepted

---

## Document Control

| Attribute      | Details                                       |
| -------------- | --------------------------------------------- |
| ADR ID         | ADR-0003                                      |
| Project ID     | PRJ-005                                       |
| Project Name   | Piddy (`piddy`)                               |
| Decision Title | Package the Python C Backend in Supported Native Wheels |
| ADR Version    | 1.0.4                                         |
| Status         | Accepted                                      |
| Author         | Agra Yuda                                     |
| Created Date   | 2026-12-28                                    |
| Last Updated   | 2026-12-28                                    |
| Supersedes     | N/A                                           |
| Superseded By  | N/A                                           |
| Related ADRs   | ADR-0001                                      |

---

# 1. Context & Problem Statement

## 1.1. Background

Piddy provides a C99 PID core and a Python API that uses `ctypes` when a shared library is present, with a pure-Python fallback. The Python package is installed from PyPI using `uv` or `pip`. The initial universal wheel contains Python code only, so ordinary installation selects the Python fallback even on systems where Piddy intends to provide a compiled C backend.

## 1.2. Problem Statement

The C backend currently requires a separate source checkout, a compiler, and manual placement of a platform-named library. This is not a reliable dependency installation path, and the existing loader searches outside the installed `piddy` package directory. Piddy must own the build and distribution of its Python C backend so applications can keep using the package API without vendoring Piddy source.

## 1.3. Decision Drivers

- Normal `uv` and `pip` installs should activate the C backend on supported platforms.
- Unsupported platforms must retain the compiler-free pure-Python fallback.
- The C source remains single-source and portable for embedded and desktop consumers.
- The packaged native library must be discoverable relative to the installed package.
- CI must verify loading and C/Python parity from built wheels.
- Release automation should cover a small, maintainable initial OS and architecture matrix.

---

# 2. Decision

## 2.1. Proposed / Selected Decision

Piddy will publish platform-specific Python wheels that bundle a shared library inside the installed `piddy` package for Windows x64 and Linux x64. macOS and other unsupported platforms will use the universal pure-Python wheel. The loader will search for the native library inside the package directory and use the existing Python implementation when no compatible library is present.

## 2.2. Decision Rationale

Building from the project's C source during wheel creation keeps ownership in Piddy and removes the need for downstream applications to compile or copy Piddy files. Package-relative discovery works with normal wheel installation layouts. A universal wheel preserves installation compatibility on platforms outside the initial matrix, while platform tags let installers select a native wheel where available. Installed-wheel checks provide evidence that packaging, loading, and backend parity work together.

## 2.3. Alternatives Considered

| Alternative                                     | Advantages                                     | Disadvantages                                                     | Reason for Selection / Rejection                                     |
| ----------------------------------------------- | ---------------------------------------------- | ----------------------------------------------------------------- | -------------------------------------------------------------------- |
| Platform wheels with bundled shared library     | Normal installation activates C; package-owned | Requires OS/architecture CI and native build maintenance          | **Selected** — meets normal-install goal and keeps Python fallback.  |
| Keep universal Python wheel and manual C build  | Simple PyPI release; no native wheel matrix    | Requires compiler, source checkout, and manual library copy       | **Rejected** — leaves the reported installation bottleneck in place. |
| Compile at end-user install time                | Can target more local systems                  | Requires a compiler and reliable build tooling on users' machines | **Rejected** — makes basic installation less reliable.               |
| Vendor or compile Piddy inside each application | Application controls its own build             | Duplicates source ownership and maintenance downstream            | **Rejected** — conflicts with package ownership.                     |

## 2.4. Supporting Evidence

- The existing loader uses `ctypes` to bind the C API and already has a pure-Python fallback.
- The C source is a standalone C99 implementation with no external runtime dependencies.
- The release workflow can build platform wheels using `cibuildwheel` and publish them with the existing PyPI trusted-publishing setup.

---

# 3. Consequences

## 3.1. Positive Consequences

- Supported-platform users receive the C backend through ordinary package installation.
- Applications use the Piddy package API without vendoring its C source.
- Unsupported platforms retain the universal pure-Python distribution.
- The loader only needs to inspect files in its own package directory.
- Wheel CI checks that the installed artifact loads C and matches Python output and P/I/D terms.

## 3.2. Negative Consequences / Trade-offs

- Piddy maintains platform build jobs and must investigate native compiler or linker differences.
- Native wheels increase release artifact count and require platform-specific testing time.
- The universal wheel intentionally runs the Python backend, including on supported platforms if users select it directly.
- macOS users do not receive the C backend from normal package installation and use the pure-Python fallback.

## 3.3. Risks & Mitigations

| Risk                                      | Potential Impact                          | Mitigation Strategy                                                      |
| ----------------------------------------- | ----------------------------------------- | ------------------------------------------------------------------------ |
| Native compilation differs across runners | Release wheel fails to build or load      | Build and smoke-test each matrix wheel in CI before publication.         |
| Wheel omits or misnames the library       | Package silently selects Python backend   | Installed-wheel CI asserts C availability and compares all result terms. |
| Platform is outside the native wheel matrix | User does not receive C backend         | Publish a universal fallback wheel and extend the matrix when runner capacity permits. |
| C and Python behavior diverges            | Results differ by installed wheel/backend | Run parity checks against output and P/I/D with `1e-12` tolerance.       |

## 3.4. Impact on Existing Components

The `src/piddy/` loader changes to search within its package directory. Python build configuration compiles `src/piddy.c` into the platform-named library and places it in the package wheel. Release CI builds native wheels for the defined matrix and a universal wheel. The C API and embedded/desktop packaging are unchanged.

---

# 4. Implementation Considerations

## 4.1. Implementation Approach

1. Build the shared library from `src/piddy.c` during Windows/Linux native wheel creation.
2. Include it beside the Python modules under the installed `piddy` package.
3. Mark native wheels as platform-specific and retain a no-native universal wheel.
4. Mark native distributions as containing extension modules so setuptools places the shared library in wheel `platlib`; Linux `auditwheel` requires native binaries there.
5. Configure `cibuildwheel` for CPython 3.12–3.14 on Windows x64 and Linux x64 runners.
6. In each wheel build, install the wheel in the test environment, assert C backend availability, then compare output and P/I/D values against `use_c=False`.
7. Publish all artifacts through the existing release-triggered PyPI workflow.

## 4.2. Affected Components

| Component                                  | Expected Changes                                                       |
| ------------------------------------------ | ---------------------------------------------------------------------- |
| `setup.py`, `pyproject.toml`               | Windows/Linux native library build, `platlib` placement, wheel tagging and CI checks. |
| `src/piddy/pid.py`                         | Package-relative library discovery and fallback behavior.              |
| `.github/workflows/ci.yml`                 | Build and test the supported native wheel matrix on changes.           |
| `.github/workflows/python-publish.yml`     | Build and publish universal and platform-specific distributions.       |
| `README.md`, PSD, coding standards, AGENTS | Document installation, support matrix, and validation workflow.        |
| `tests/`                                   | Preserve backend parity coverage; wheel CI checks installed artifacts. |

## 4.3. Dependencies & Requirements

- Build-time dependencies: setuptools, wheel, and cibuildwheel in release CI.
- Native wheel builders require a C compiler toolchain supplied by the runner.
- Runtime dependencies remain empty; the C backend uses only the platform C runtime and Python `ctypes`.

## 4.4. Migration / Transition Plan

Publish the universal wheel and Windows/Linux native wheels together in version 0.3.0. macOS uses the universal pure-Python wheel because repeated macOS runner queue delays made the native wheel impractical for this release. Version 0.2.0 is already published and its artifacts cannot be replaced; the project owner selected 0.3.0 as the next release version. Applications continue to install and import `piddy` normally. No downstream source changes or manual library placement are required. Existing environments can upgrade to the new release.

---

# 5. Validation & Review

## 5.1. Validation Criteria

- Native wheels are produced for Windows x64 and Linux x64.
- Each native wheel contains the expected shared library under `piddy/`.
- Importing an installed native wheel reports C backend availability.
- C backend output and P/I/D terms match the pure-Python backend within `1e-12`.
- The universal wheel installs and runs with the pure-Python fallback, including on macOS.

## 5.2. Verification Method

Run the project C build and Python verification commands in the order specified by `AGENTS.md`. Run the release workflow's `cibuildwheel` jobs to build, install, and smoke-test each native wheel. Build the universal wheel with native compilation disabled and inspect its behavior as a fallback distribution.

## 5.3. Review Conditions

Revisit this decision if macOS runner capacity improves enough for reliable wheel CI, user demand justifies another platform, or packaging standards provide a materially simpler way to bundle the standalone C library while preserving fallback behavior.

---

# 6. References & Related Materials

## 6.1. References

1. [cibuildwheel documentation](https://cibuildwheel.pypa.io/en/stable/)
2. [Python Packaging User Guide: binary distributions](https://packaging.python.org/en/latest/discussions/package-formats/)

## 6.2. Related Project Documents

| Document                 | Reference                                      | Relationship                                         |
| ------------------------ | ---------------------------------------------- | ---------------------------------------------------- |
| Project Specification    | `docs/PROJECT_SPECIFICATION.md`                | Defines the native wheel requirement and validation. |
| Project Coding Standards | `docs/PROJECT_CODING_STANDARDS.md`             | Defines loader and fallback conventions.             |
| Initial Architecture ADR | `docs/adr/0001-core-pid-math-api-packaging.md` | Defines the C core and Python fallback architecture. |
| Python release workflow  | `.github/workflows/python-publish.yml`         | Implements platform build and publication.           |

---

# 7. Revision History

| Version | Date       | Author    | Description of Changes                                   |
| ------- | ---------- | --------- | -------------------------------------------------------- |
| 1.0.0   | 2026-12-28 | Agra Yuda | Decision for Python native wheel packaging and fallback. |
| 1.0.1   | 2026-12-28 | Agra Yuda | Updated the planned release version to 0.3.0.            |
| 1.0.2   | 2026-12-28 | Agra Yuda | Required native wheel contents in `platlib` for auditwheel. |
| 1.0.3   | 2026-12-28 | Agra Yuda | Combined macOS builds into a single universal2 wheel.      |
| 1.0.4   | 2026-12-28 | Agra Yuda | Dropped macOS native wheels due to persistent runner queue delays. |

---

**END OF DOCUMENT**
