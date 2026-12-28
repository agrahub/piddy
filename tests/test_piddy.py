"""Four-layer mathematically grounded test suite for Piddy."""

from __future__ import annotations

import math

import pytest

from piddy import (
    DerivMode,
    PIDController,
    PurePythonPID,
    get_backend_name,
    is_c_backend_available,
)


def _make_controllers(
    kp: float,
    ki: float,
    kd: float,
    out_min: float = -math.inf,
    out_max: float = math.inf,
    tau: float = 0.0,
    deriv_mode: DerivMode = DerivMode.ON_MEASUREMENT,
) -> list[PIDController]:
    ctrls = [
        PIDController(
            kp, ki, kd, out_min, out_max, tau, deriv_mode=deriv_mode, use_c=False
        )
    ]
    if is_c_backend_available():
        ctrls.append(
            PIDController(
                kp, ki, kd, out_min, out_max, tau, deriv_mode=deriv_mode, use_c=True
            )
        )
    return ctrls


def test_pure_p_step_exact() -> None:
    for pid in _make_controllers(kp=2.5, ki=0.0, kd=0.0):
        result = pid.update(setpoint=4.0, measurement=1.0, dt=0.01)
        assert math.isclose(result.output, 7.5, rel_tol=1e-12, abs_tol=1e-12)
        assert result.p == 7.5
        assert result.i == 0.0
        assert result.d == 0.0


def test_pure_i_constant_error_exact() -> None:
    dt = 0.1
    steps = 10
    for pid in _make_controllers(kp=0.0, ki=3.0, kd=0.0):
        u = 0.0
        for _ in range(steps):
            u = pid.update(setpoint=2.0, measurement=0.0, dt=dt).output
        expected = 3.0 * (2.0 * steps * dt)
        assert math.isclose(u, expected, rel_tol=1e-12, abs_tol=1e-12)


def test_pid_result_terms_follow_accepted_integral() -> None:
    pid = PIDController(2.0, 1.0, 0.5, out_min=-3.0, out_max=3.0, use_c=False)
    first = pid.update(1.0, 0.0, 0.1)
    assert first == (2.1, 2.0, 0.1, 0.0)
    saturated = pid.update(10.0, 0.0, 0.1)
    assert saturated.output == 3.0
    assert saturated.p == 20.0
    assert saturated.i == first.i
    assert saturated.d == 0.0
    assert pid.update(10.0, 0.0, 0.0) == saturated
    pid.reset()
    assert pid.update(0.0, 0.0, 0.1) == (0.0, 0.0, 0.0, 0.0)


def test_pure_d_ramp_on_error_and_measurement() -> None:
    dt = 0.05
    slope = 4.0
    for pid in _make_controllers(
        kp=0.0, ki=0.0, kd=1.5, tau=0.0, deriv_mode=DerivMode.ON_ERROR
    ):
        u0 = pid.update(setpoint=0.0, measurement=0.0, dt=dt).output
        assert math.isclose(u0, 0.0, abs_tol=1e-12)
        u1 = pid.update(setpoint=slope * dt, measurement=0.0, dt=dt).output
        assert math.isclose(u1, 1.5 * slope, rel_tol=1e-12, abs_tol=1e-12)

    for pid in _make_controllers(
        kp=0.0, ki=0.0, kd=1.5, tau=0.0, deriv_mode=DerivMode.ON_MEASUREMENT
    ):
        u0 = pid.update(setpoint=10.0, measurement=0.0, dt=dt).output
        assert math.isclose(u0, 0.0, abs_tol=1e-12)
        u1 = pid.update(setpoint=10.0, measurement=slope * dt, dt=dt).output
        assert math.isclose(u1, -1.5 * slope, rel_tol=1e-12, abs_tol=1e-12)


def test_derivative_filter_decay_exact() -> None:
    dt = 0.01
    tau = 0.09
    alpha = dt / (tau + dt)
    for pid in _make_controllers(
        kp=0.0, ki=0.0, kd=1.0, tau=tau, deriv_mode=DerivMode.ON_ERROR
    ):
        assert pid.update(0.0, 0.0, dt).output == 0.0
        u1 = pid.update(1.0, 0.0, dt).output
        expected1 = alpha * (1.0 / dt)
        assert math.isclose(u1, expected1, rel_tol=1e-12, abs_tol=1e-12)
        u2 = pid.update(1.0, 0.0, dt).output
        expected2 = expected1 * (1.0 - alpha)
        assert math.isclose(u2, expected2, rel_tol=1e-12, abs_tol=1e-12)


def _simulate_first_order(
    pid: PIDController, steps: int = 400, dt: float = 0.05
) -> float:
    """First-order thermal/RC plant: y[k+1] = a*y[k] + b*u[k]."""
    y = 0.0
    a = 0.95
    b = 0.05
    sp = 10.0
    for _ in range(steps):
        u = pid.update(sp, y, dt).output
        y = a * y + b * u
    return y


def test_first_order_zero_steady_state_error() -> None:
    for pid in _make_controllers(kp=2.0, ki=1.5, kd=0.1, out_min=-50.0, out_max=50.0):
        final_y = _simulate_first_order(pid)
        assert abs(10.0 - final_y) < 0.05


def _simulate_second_order_overshoot(kd: float) -> float:
    """Underdamped mass-spring-damper: verify higher Kd reduces peak overshoot."""
    pid = PurePythonPID(kp=12.0, ki=2.0, kd=kd, out_min=-100.0, out_max=100.0)
    x = 0.0
    v = 0.0
    dt = 0.01
    sp = 1.0
    peak = 0.0
    for _ in range(500):
        u = pid.update(sp, x, dt).output
        acc = u - 4.0 * x - 0.5 * v
        v += acc * dt
        x += v * dt
        if x > peak:
            peak = x
    return peak - sp


def test_damping_reduces_overshoot() -> None:
    overshoot_low_d = _simulate_second_order_overshoot(kd=0.5)
    overshoot_high_d = _simulate_second_order_overshoot(kd=4.0)
    assert overshoot_high_d < overshoot_low_d


def test_anti_windup_recovers_immediately() -> None:
    dt = 0.1
    for pid in _make_controllers(kp=1.0, ki=5.0, kd=0.0, out_min=-10.0, out_max=10.0):
        for _ in range(50):
            u = pid.update(setpoint=100.0, measurement=0.0, dt=dt).output
            assert u == 10.0
        u_after = pid.update(setpoint=-10.0, measurement=0.0, dt=dt).output
        assert u_after < 10.0


def test_bumpless_reset_repeatability() -> None:
    seq = [(1.0, 0.0), (1.0, 0.3), (1.0, 0.8), (1.0, 1.05)]
    for pid in _make_controllers(kp=2.0, ki=0.5, kd=0.2, out_min=-10.0, out_max=10.0):
        run1 = [pid.update(sp, y, 0.01) for sp, y in seq]
        pid.reset()
        run2 = [pid.update(sp, y, 0.01) for sp, y in seq]
        assert run1 == run2


def test_invalid_dt_and_nan_protection() -> None:
    for pid in _make_controllers(kp=1.0, ki=1.0, kd=1.0):
        u0 = pid.update(5.0, 2.0, 0.01)
        assert math.isfinite(u0.output)
        assert pid.update(5.0, 2.0, 0.0) == u0
        assert pid.update(5.0, 2.0, -0.1) == u0
        assert pid.update(math.nan, 2.0, 0.01) == u0
        assert pid.update(5.0, math.inf, 0.01) == u0


def test_backend_helper_returns_string() -> None:
    assert isinstance(get_backend_name(), str)


@pytest.mark.skipif(
    not is_c_backend_available(), reason="C shared library not compiled"
)
def test_c_python_parity() -> None:
    for mode in (DerivMode.ON_MEASUREMENT, DerivMode.ON_ERROR):
        py_pid = PIDController(
            kp=3.2,
            ki=1.4,
            kd=0.6,
            out_min=-15.0,
            out_max=15.0,
            tau=0.05,
            deriv_mode=mode,
            use_c=False,
        )
        c_pid = PIDController(
            kp=3.2,
            ki=1.4,
            kd=0.6,
            out_min=-15.0,
            out_max=15.0,
            tau=0.05,
            deriv_mode=mode,
            use_c=True,
        )
        inputs = [
            (1.0, 0.0, 0.01),
            (1.0, 0.2, 0.01),
            (10.0, 0.5, 0.02),
            (10.0, 12.0, 0.01),
            (-5.0, 11.0, 0.01),
            (-5.0, -4.8, 0.01),
            (-5.0, -5.0, 0.0),
        ]
        for sp, y, dt in inputs:
            result_py = py_pid.update(sp, y, dt)
            result_c = c_pid.update(sp, y, dt)
            for value_c, value_py in zip(result_c, result_py, strict=True):
                assert math.isclose(value_c, value_py, rel_tol=1e-12, abs_tol=1e-12)
