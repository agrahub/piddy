"""Python wrapper for Piddy C99 PID controller with pure-Python fallback."""

from __future__ import annotations

import ctypes
import math
import sys
from enum import IntEnum
from pathlib import Path
from typing import NamedTuple


class DerivMode(IntEnum):
    """Derivative calculation mode matching C pid_deriv_mode_t."""

    ON_MEASUREMENT = 0
    ON_ERROR = 1


class PIDResult(NamedTuple):
    """Output and component contributions from one controller update."""

    output: float
    p: float
    i: float
    d: float


class _CPidCtrl(ctypes.Structure):
    _fields_ = [
        ("kp", ctypes.c_double),
        ("ki", ctypes.c_double),
        ("kd", ctypes.c_double),
        ("out_min", ctypes.c_double),
        ("out_max", ctypes.c_double),
        ("tau", ctypes.c_double),
        ("deriv_mode", ctypes.c_int),
        ("integral", ctypes.c_double),
        ("prev_measurement", ctypes.c_double),
        ("prev_error", ctypes.c_double),
        ("prev_deriv", ctypes.c_double),
        ("last_output", ctypes.c_double),
        ("last_p", ctypes.c_double),
        ("last_i", ctypes.c_double),
        ("last_d", ctypes.c_double),
        ("initialized", ctypes.c_int),
    ]


def _load_c_library() -> ctypes.CDLL | None:
    """Attempt to locate and load the compiled C99 shared library."""
    src_dir = Path(__file__).resolve().parent.parent
    if sys.platform.startswith("win"):
        candidates = [src_dir / "piddy.dll"]
    elif sys.platform == "darwin":
        candidates = [src_dir / "libpiddy.dylib"]
    else:
        candidates = [src_dir / "libpiddy.so"]

    for path in candidates:
        if path.exists():
            try:
                lib = ctypes.CDLL(str(path))
                lib.pid_init.argtypes = [
                    ctypes.POINTER(_CPidCtrl),
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.c_double,
                ]
                lib.pid_init.restype = None

                lib.pid_set_deriv_mode.argtypes = [
                    ctypes.POINTER(_CPidCtrl),
                    ctypes.c_int,
                ]
                lib.pid_set_deriv_mode.restype = None

                lib.pid_reset.argtypes = [ctypes.POINTER(_CPidCtrl)]
                lib.pid_reset.restype = None

                lib.pid_update.argtypes = [
                    ctypes.POINTER(_CPidCtrl),
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.c_double,
                ]
                lib.pid_update.restype = ctypes.c_double
                lib.pid_update_with_terms.argtypes = [
                    ctypes.POINTER(_CPidCtrl),
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double),
                ]
                lib.pid_update_with_terms.restype = ctypes.c_double
                return lib
            except OSError:
                return None
    return None


_C_LIB = _load_c_library()


def is_c_backend_available() -> bool:
    """Return True if the compiled C99 shared library is loaded."""
    return _C_LIB is not None


def get_backend_name() -> str:
    """Return human-readable name of the active default backend."""
    return "C (ctypes)" if _C_LIB is not None else "Pure Python"


def _clamp(value: float, lo: float, hi: float) -> float:
    if lo <= hi:
        if value < lo:
            return lo
        if value > hi:
            return hi
    return value


class PurePythonPID:
    """Pure-Python reference implementation matching src/piddy.c."""

    def __init__(
        self,
        kp: float,
        ki: float,
        kd: float,
        out_min: float = -math.inf,
        out_max: float = math.inf,
        tau: float = 0.0,
        deriv_mode: DerivMode = DerivMode.ON_MEASUREMENT,
    ) -> None:
        self.kp = float(kp)
        self.ki = float(ki)
        self.kd = float(kd)
        self.out_min = float(out_min)
        self.out_max = float(out_max)
        self.tau = float(tau)
        self.deriv_mode = DerivMode(deriv_mode)

        self.integral = 0.0
        self.prev_measurement = 0.0
        self.prev_error = 0.0
        self.prev_deriv = 0.0
        self.last_output = 0.0
        self.last_p = 0.0
        self.last_i = 0.0
        self.last_d = 0.0
        self.initialized = False

    def set_deriv_mode(self, mode: DerivMode) -> None:
        """Configure derivative calculation mode."""
        self.deriv_mode = DerivMode(mode)

    def reset(self) -> None:
        """Reset internal state for bumpless restart."""
        self.integral = 0.0
        self.prev_measurement = 0.0
        self.prev_error = 0.0
        self.prev_deriv = 0.0
        self.last_output = 0.0
        self.last_p = 0.0
        self.last_i = 0.0
        self.last_d = 0.0
        self.initialized = False

    def update(self, setpoint: float, measurement: float, dt: float) -> PIDResult:
        """Return output and P/I/D contributions from one update."""
        if (
            dt <= 0.0
            or not math.isfinite(dt)
            or not math.isfinite(setpoint)
            or not math.isfinite(measurement)
        ):
            return PIDResult(self.last_output, self.last_p, self.last_i, self.last_d)

        error = setpoint - measurement
        p_term = self.kp * error

        raw_deriv = 0.0
        if self.initialized:
            if self.deriv_mode == DerivMode.ON_MEASUREMENT:
                raw_deriv = -(measurement - self.prev_measurement) / dt
            else:
                raw_deriv = (error - self.prev_error) / dt

        filtered_deriv = raw_deriv
        if self.tau > 0.0:
            alpha = dt / (self.tau + dt)
            if self.initialized:
                filtered_deriv = self.prev_deriv + alpha * (raw_deriv - self.prev_deriv)
            else:
                filtered_deriv = 0.0

        d_term = self.kd * filtered_deriv

        candidate_integral = self.integral + error * dt
        i_term_candidate = self.ki * candidate_integral
        u_unclamped = p_term + i_term_candidate + d_term

        saturated_high = u_unclamped > self.out_max
        saturated_low = u_unclamped < self.out_min

        windup_pos = saturated_high and (self.ki * error > 0.0)
        windup_neg = saturated_low and (self.ki * error < 0.0)

        if not (windup_pos or windup_neg):
            self.integral = candidate_integral

        i_term = self.ki * self.integral
        output = _clamp(p_term + i_term + d_term, self.out_min, self.out_max)

        self.prev_measurement = measurement
        self.prev_error = error
        self.prev_deriv = filtered_deriv
        self.last_output = output
        self.last_p = p_term
        self.last_i = i_term
        self.last_d = d_term
        self.initialized = True

        return PIDResult(output, p_term, i_term, d_term)


class PIDController:
    """Unified PID controller using C99 ctypes when available, else pure Python."""

    def __init__(
        self,
        kp: float,
        ki: float,
        kd: float,
        out_min: float = -math.inf,
        out_max: float = math.inf,
        tau: float = 0.0,
        deriv_mode: DerivMode = DerivMode.ON_MEASUREMENT,
        use_c: bool = True,
    ) -> None:
        self._c_lib = _C_LIB if use_c else None
        self._c_state: _CPidCtrl | None = None
        self._py_ctrl: PurePythonPID | None = None

        if self._c_lib is not None:
            state = _CPidCtrl()
            self._c_lib.pid_init(ctypes.byref(state), kp, ki, kd, out_min, out_max, tau)
            self._c_lib.pid_set_deriv_mode(ctypes.byref(state), int(deriv_mode))
            self._c_state = state
            self.backend = "C (ctypes)"
        else:
            self._py_ctrl = PurePythonPID(
                kp=kp,
                ki=ki,
                kd=kd,
                out_min=out_min,
                out_max=out_max,
                tau=tau,
                deriv_mode=deriv_mode,
            )
            self.backend = "Pure Python"

    def set_deriv_mode(self, mode: DerivMode) -> None:
        """Configure derivative calculation mode."""
        if self._c_lib is not None and self._c_state is not None:
            self._c_lib.pid_set_deriv_mode(ctypes.byref(self._c_state), int(mode))
        elif self._py_ctrl is not None:
            self._py_ctrl.set_deriv_mode(mode)

    def reset(self) -> None:
        """Reset internal state for bumpless restart."""
        if self._c_lib is not None and self._c_state is not None:
            self._c_lib.pid_reset(ctypes.byref(self._c_state))
        elif self._py_ctrl is not None:
            self._py_ctrl.reset()

    def update(self, setpoint: float, measurement: float, dt: float) -> PIDResult:
        """Return output and P/I/D contributions from one update."""
        if self._c_lib is not None and self._c_state is not None:
            p_term = ctypes.c_double()
            i_term = ctypes.c_double()
            d_term = ctypes.c_double()
            output = self._c_lib.pid_update_with_terms(
                ctypes.byref(self._c_state),
                setpoint,
                measurement,
                dt,
                ctypes.byref(p_term),
                ctypes.byref(i_term),
                ctypes.byref(d_term),
            )
            return PIDResult(output, p_term.value, i_term.value, d_term.value)
        assert self._py_ctrl is not None
        return self._py_ctrl.update(setpoint, measurement, dt)
