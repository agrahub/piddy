# AGENTS.md

## 1. Project Context

- **Project Name:** Piddy (`piddy`)
- **Project Description:** Lightweight, zero-dependency C99 PID controller library packaged for Python (`ctypes` + pure-Python fallback), PlatformIO/Arduino, and desktop C/C++ (CMake `FetchContent` / drop-in).
- **Project Specification:** `docs/PROJECT_SPECIFICATION.md`

Before performing significant work, understand the relevant project context and existing implementation.

## 2. Documentation References

| Document                             | When to Consult                                                                   |
| ------------------------------------ | --------------------------------------------------------------------------------- |
| `README.md`                          | Understanding the project, installation, configuration, and usage.                |
| `docs/PROJECT_SPECIFICATION.md`      | Understanding requirements, scope, constraints, and expected behavior.            |
| `docs/PROJECT_CODING_STANDARDS.md`   | Understanding C99 and Python coding conventions.                                  |
| `docs/methodology.md`                | Checking exact discrete PID equations, filter math, and 4-layer test definitions. |
| `docs/adr/`                          | Understanding existing architectural and technical decisions.                     |
| `SOFTWARE_DEVELOPMENT_GUIDELINES.md` | Understanding general software engineering principles.                            |

## 3. Task Execution Workflow

1. **Understand:** Identify scope, inspect relevant files, consult applicable docs, clarify ambiguities.
2. **Plan:** Determine minimal necessary changes and affected files.
3. **Implement:** Follow `docs/PROJECT_CODING_STANDARDS.md` and preserve zero-dependency portability in `src/piddy.h` and `src/piddy.c`.
4. **Verify:** Compile the C99 shared library and run Python checks in this exact order:
   ```bash
   uv run ruff format .
   uv run ruff check .
   uv run pyright .
   uv run pytest
   ```
   For Python packaging changes, also build a universal wheel and source distribution. `.github/workflows/ci.yml` runs the `cibuildwheel` platform matrix and must assert that installed wheels load the C backend and match pure-Python output and P/I/D terms.
5. **Report:** Summarize changes, files touched, verification results, and any remaining issues or limitations.

## 4. Documentation and Decision Management

- Consult the PSD before changing requirements or scope.
- Consult `docs/adr/0001-core-pid-math-api-packaging.md` before changing core PID math, `PIDDY_REAL`, or C symbol naming.
- Update the PSD when requirements/scope change, and `README.md` when setup or usage changes.
- Update `docs/adr/` when making a significant packaging decision; keep the documented wheel matrix and package-relative loader behavior consistent across the README, PSD, coding standards, and workflows.
- Avoid duplicating information across documents.

## 5. Change and Operation Boundaries

- Limit changes to the requested scope.
- Do not add OS/hardware headers or runtime dependencies to `src/piddy.h` or `src/piddy.c`.
- Do not commit, push, publish, deploy, or delete existing work without explicit authorization.
- Do not claim that a check or build succeeded unless it was actually executed.

## 6. Completion Criteria

A task is complete when requested changes are implemented, relevant C build and Python verification commands have passed, necessary docs are updated, and remaining limitations are reported.
