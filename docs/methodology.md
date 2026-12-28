# Piddy — Mathematical & Verification Methodology

## 1. Overview

**Piddy** implements a discrete-time, parallel-form **Proportional–Integral–Derivative (PID)** controller designed for deterministic execution in both C99 (`src/piddy.h`, `src/piddy.c`) and Python (`src/piddy/`).

### Parameters & Signals

|        Symbol        | C / Python Name      | Description                                                                                                |
| :------------------: | :------------------- | :--------------------------------------------------------------------------------------------------------- |
|        $r_k$         | `setpoint`           | Desired target value at step $k$                                                                           |
|        $y_k$         | `measurement`        | Measured process variable at step $k$                                                                      |
|        $e_k$         | `error`              | Tracking error: $e_k = r_k - y_k$                                                                          |
|      $\Delta t$      | `dt`                 | Fixed or elapsed sample interval ($\text{s}$, must be $> 0$)                                               |
|        $K_p$         | `kp`                 | Proportional gain                                                                                          |
|        $K_i$         | `ki`                 | Integral gain                                                                                              |
|        $K_d$         | `kd`                 | Derivative gain                                                                                            |
|        $\tau$        | `tau`                | First-order low-pass filter time constant for the derivative term ($\text{s}$; $\le 0$ disables filtering) |
| $u_{\min}, u_{\max}$ | `out_min`, `out_max` | Actuator/output saturation limits ($u_{\min} \le u_{\max}$)                                                |

### Internal State

At each step $k$, the controller maintains:

- $I_{k-1}$ (`integral`): Accumulated integral contribution (stored pre-multiplied by $K_i$ or as $\sum e \Delta t$; storing $\sum e \Delta t$ keeps analytical tests direct and gain-independent).
- $D_{k-1}$ (`prev_deriv`): Previous filtered derivative output (for the low-pass filter).
- $y_{k-1}$ (`prev_measurement`): Previous measurement (used in derivative-on-measurement mode).
- $e_{k-1}$ (`prev_error`): Previous error (used in derivative-on-error mode).
- `initialized`: Boolean flag preventing a spurious derivative spike on the very first call after `pid_init()` or `pid_reset()`.

---

## 2. Discrete Parallel PID Formulation

The total raw control output at step $k$ is the sum of three independent terms:
$$u_{\text{raw}, k} = P_k + I_k + D_k$$

Each update exposes the clamped output and its component contributions as
`PIDResult(output, p, i, d)` in Python. `p` is $P_k$, `i` is the accepted
post-anti-windup integral contribution, and `d` is the filtered derivative
contribution. C callers can use `pid_update_with_terms()` to receive these
components through optional pointers; `pid_update()` remains output-only.

### 2.1 Proportional Term

$$P_k = K_p \cdot e_k$$

### 2.2 Integral Term (Forward/Rectangular Accumulation)

A candidate integral update is computed as:
$$I_{\text{cand}, k} = I_{k-1} + e_k \cdot \Delta t$$

### 2.3 Derivative Term (Configurable Mode)

1. **Derivative-on-Measurement (Default):**
   Avoids derivative kick during instantaneous setpoint jumps:
   $$d_{\text{raw}, k} = -\frac{y_k - y_{k-1}}{\Delta t}$$

2. **Derivative-on-Error (Optional):**
   Follows the classic textbook error-rate formulation:
   $$d_{\text{raw}, k} = \frac{e_k - e_{k-1}}{\Delta t}$$

On the first step after initialization or `reset()` (`initialized == false`), $d_{\text{raw}, k} = 0$.

### 2.4 First-Order Low-Pass Derivative Filter

To attenuate high-frequency measurement noise, when $\tau > 0$:
$$\alpha = \frac{\Delta t}{\tau + \Delta t}, \qquad d_{\text{filt}, k} = d_{\text{filt}, k-1} + \alpha \left(d_{\text{raw}, k} - d_{\text{filt}, k-1}\right)$$
When $\tau \le 0$, filtering is bypassed:
$$d_{\text{filt}, k} = d_{\text{raw}, k}$$
The derivative term contribution is:
$$D_k = K_d \cdot d_{\text{filt}, k}$$

---

## 3. Saturation & Conditional Integration Anti-Windup

Let the unsaturated output using the candidate integral be:
$$u_{\text{cand}, k} = P_k + K_i \cdot I_{\text{cand}, k} + D_k$$

After deciding whether to accept the candidate integral, clamp the sum of the
resulting components:
$$u_k = \operatorname{clamp}(P_k + I_k + D_k,\; u_{\min},\; u_{\max})$$

**Conditional Integration Rule (Clamping):**
Accept $I_k = I_{\text{cand}, k}$ **only** if one of the following holds:

1. The output is **not** saturated ($u_{\text{cand}, k} = u_k$), **or**
2. The error drives the output **away from** saturation:
   - Saturated high ($u_{\text{cand}, k} > u_{\max}$) and $K_i \cdot e_k < 0$, or
   - Saturated low ($u_{\text{cand}, k} < u_{\min}$) and $K_i \cdot e_k > 0$.

Otherwise, freeze the integrator: $I_k = I_{k-1}$.

---

## 4. Safety & Numerical Safeguards

- **Invalid timestep ($\Delta t \le 0$):** Do not divide by zero or mutate internal state; return the previously clamped output or `0.0` (ensuring zero `NaN`/`Inf` propagation).
- **Bumpless `reset()`:** Clears `integral`, `prev_deriv`, `prev_measurement`, `prev_error`, and sets `initialized = false` so re-running an identical input sequence yields bit-for-bit identical output.
- **Configurable Precision (`PIDDY_REAL`):**
  ```c
  #ifndef PIDDY_REAL
  #define PIDDY_REAL double
  #endif
  typedef PIDDY_REAL pid_real_t;
  ```
  Defaults to `double` for desktop and Python parity; embedded users can compile with `-DPIDDY_REAL=float` for MCUs without double-precision FPUs.

---

## 5. Four-Layer Verification Methodology (`pytest`)

1. **Layer 1 — Exact Closed-Form Analytical Checks:**
   - _Pure P:_ Constant error $e_k = r$ yields exact $u_k = K_p r$.
   - _Pure I:_ Constant error over $N$ steps yields exact $u_N = K_i \cdot N \cdot r \cdot \Delta t$.
   - _Pure D:_ Linear ramp ($y_k = -m t_k$ or $e_k = m t_k$) yields exact $u_k = K_d m$ after the first step.
   - _Derivative Filter:_ Step input with $\tau > 0$ decays geometrically according to $\alpha = \frac{\Delta t}{\tau + \Delta t}$.
2. **Layer 2 — Plant-in-the-Loop Stability Checks:**
   - _1st-Order Plant_ ($x_{k+1} = a x_k + b u_k$): Verify steady-state error $|r - y_k| < \epsilon$ with $K_i > 0$.
   - _2nd-Order Mass–Spring–Damper:_ Verify increasing $K_d$ reduces peak overshoot and that an impulse disturbance is rejected back to setpoint.
3. **Layer 3 — Edge Cases & Safety Invariants:**
   - Anti-windup recovery (immediate sign reversal response after sustained saturation).
   - Repeatability after `reset()`.
   - Safe handling of `dt <= 0` and zero gains (no `NaN`/`Inf`).
4. **Layer 4 — Exact C–Python Parity:**
   - Execute identical test vectors against both the pure-Python `PIDController` and the compiled C99 shared library (`ctypes`). Platform-wheel CI additionally installs the built wheel and checks that the packaged library loads and matches the fallback.
   - Assert `math.isclose(c_out, py_out, rel_tol=tol, abs_tol=tol)` where `tol = 1e-12` for `double` and `1e-5` for `float`.

---

**End of Document**
