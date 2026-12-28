"""Smoke-test an installed native wheel and compare it with the fallback."""

from __future__ import annotations

import math

from piddy import PIDController, is_c_backend_available


def main() -> None:
    assert is_c_backend_available()
    c_pid = PIDController(1.2, 0.4, 0.3)
    py_pid = PIDController(1.2, 0.4, 0.3, use_c=False)
    for setpoint, measurement, dt in ((2.0, 0.5, 0.1), (2.2, 0.8, 0.1)):
        c_result = c_pid.update(setpoint, measurement, dt)
        py_result = py_pid.update(setpoint, measurement, dt)
        assert all(
            math.isclose(c_value, py_value, rel_tol=1e-12, abs_tol=1e-12)
            for c_value, py_value in zip(c_result, py_result, strict=True)
        )


if __name__ == "__main__":
    main()
