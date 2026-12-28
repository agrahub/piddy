# ARCHITECTURE DECISION RECORD (ADR)

> **Document purpose:** Record, explain, and preserve significant architectural and technical decisions made during a project's lifecycle.
>
> **Reference:** Michael Nygard's Architecture Decision Record (ADR) format.
>
> **ADR Status:** Accepted

---

## Document Control

| Attribute      | Details                              |
| -------------- | ------------------------------------ |
| ADR ID         | ADR-0002                             |
| Project ID     | PRJ-005                              |
| Project Name   | Piddy (`piddy`)                      |
| Decision Title | Return PID Component State Per Update |
| ADR Version    | 1.0.0                                |
| Status         | Accepted                             |
| Author         | Agra Yuda                            |
| Created Date   | 2026-12-28                           |
| Last Updated   | 2026-12-28                           |
| Supersedes     | N/A                                  |
| Superseded By  | N/A                                  |
| Related ADRs   | ADR-0001                             |

---

# 1. Context & Problem Statement

## 1.1. Background

Piddy currently returns the clamped controller output from each update. Its internals compute proportional, integral, and derivative contributions, but callers cannot inspect these terms separately.

## 1.2. Problem Statement

Consumers need the controller's P, I, and D components alongside the final output for diagnostics, tuning, and display. The C99 core and Python facade must expose consistent values while retaining the small, portable API and preserving existing C callers where practical.

## 1.3. Decision Drivers

- Expose terms from the same update and state accepted by anti-windup.
- Keep output clamping and invalid-input behavior unchanged.
- Preserve C99 portability and Python C/fallback parity.
- Keep the C output-only function source compatible.

---

# 2. Decision

## 2.1. Proposed / Selected Decision

Add `pid_update_with_terms()` to C. It returns the clamped output and writes the resulting P, I, and D contributions through optional output pointers. Keep `pid_update()` as the output-only API. In Python, `PIDController.update()` and `PurePythonPID.update()` return a four-value tuple `(output, p, i, d)`.

## 2.2. Decision Rationale

Output pointers avoid relying on compiler-specific struct-return ABI details across C shared library boundaries. Keeping the existing C function avoids breaking existing C and C++ source. A tuple is a lightweight, standard Python representation and directly reflects the four update values without introducing a dependency.

P is `kp * error`; I is `ki * integral` after conditional integration is resolved; D is `kd * filtered_derivative`. For invalid input, output remains the last output and P/I/D report the retained controller state (P and D retained from the last valid update; I retained from its integral state). Reset clears these values.

## 2.3. Alternatives Considered

| Alternative | Advantages | Disadvantages | Reason for Selection / Rejection |
| ----------- | ---------- | ------------- | -------------------------------- |
| Return a C struct from the update function | Bundles output and terms | Struct return ABI can vary across toolchains and `ctypes` boundaries | Rejected in favor of portable output pointers |
| Replace `pid_update()` with a four-term result | Single unified C function | Breaks existing C callers and ABI | Rejected to preserve compatibility |
| Add separate term getters | Small call signatures | Requires extra stored state and multiple calls | Rejected because values should be returned from the same update |

## 2.4. Supporting Evidence

The existing C calculation already resolves each component in `pid_update()`. Output pointers are supported by C99 and can be declared in `ctypes` as pointers to `c_double`.

---

# 3. Consequences

Describe the expected implications of adopting this decision.

## 3.1. Positive Consequences

- Callers can inspect each controller contribution on every update.
- C callers can continue using `pid_update()` unchanged.
- C and Python expose matching component semantics.

## 3.2. Negative Consequences / Trade-offs

- Python callers that expected a scalar from `update()` must unpack the tuple or select its first value.
- The C implementation and Python fallback must preserve component values on invalid input and reset consistently.

## 3.3. Risks & Mitigations

| Risk | Potential Impact | Mitigation Strategy |
| ---- | ---------------- | ------------------- |
| C/Python term values diverge | Diagnostics depend on backend | Extend parity checks to all returned values |
| Existing Python scalar use breaks | Consumer migration required | Document the tuple and migration in README and API docs |

## 3.4. Impact on Existing Components

The Python update return type changes. The C `pid_update()` signature remains unchanged; a new `pid_update_with_terms()` is added. The specification, methodology, README, tests, and package version will document the change.

---

# 4. Implementation Considerations

## 4.1. Implementation Approach

1. Add persistent last P/I/D values to the C and Python states.
2. Implement `pid_update_with_terms()` and retain `pid_update()` as a wrapper.
3. Return `(output, p, i, d)` from both Python implementations.
4. Extend tests to verify component values, reset, invalid inputs, and backend parity.

## 4.2. Affected Components

| Component | Expected Changes |
| --------- | ---------------- |
| `src/piddy.h`, `src/piddy.c` | Add component state and C companion update API |
| `src/piddy/pid.py` | Return output and P/I/D from both backends |
| `tests/test_piddy.py` | Verify term values and parity |
| `README.md`, project docs | Explain result and migration |
| Packaging metadata | Bump release version to 0.2.0 |

## 4.3. Dependencies & Requirements

No new dependencies. The API remains C99 and Python standard-library only.

## 4.4. Migration / Transition Plan

Python callers should change `output = pid.update(...)` to `output, p, i, d = pid.update(...)` or `output = pid.update(...)[0]`. Existing C callers of `pid_update()` require no changes.

---

# 5. Validation & Review

## 5.1. Validation Criteria

- Component terms sum to the unclamped output before saturation, with I reflecting accepted anti-windup state.
- Both Python backends return matching four-value results.
- Invalid inputs preserve output and terms; reset clears term state.
- Existing C output-only use remains available.

## 5.2. Verification Method

Compile the C99 shared library and run the repository's formatting, lint, type-check, and pytest sequence.

## 5.3. Review Conditions

Revisit if downstream usage demonstrates that named fields are needed for clarity or if a portable C ABI for a result struct becomes a project requirement.

---

# 6. References & Related Materials

## 6.1. References

1. ISO/IEC 9899:1999 (C99 standard).
2. Python standard library tuple types.

## 6.2. Related Project Documents

| Document | Reference | Relationship |
| -------- | --------- | ------------ |
| Project Specification | `docs/PROJECT_SPECIFICATION.md` | Records updated API requirement |
| ADR-0001 | `docs/adr/0001-core-pid-math-api-packaging.md` | Establishes core math and API context |
| Mathematical Methodology | `docs/methodology.md` | Defines component equations |

---

# 7. Revision History

| Version | Date | Author | Description of Changes |
| ------- | ---- | ------ | ---------------------- |
| 1.0.0 | 2026-12-28 | Agra Yuda | Initial ADR |

---

**END OF DOCUMENT**
