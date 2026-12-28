"""Piddy: Zero-dependency C99 PID controller with Python ctypes binding."""

from piddy.pid import (
    DerivMode,
    PIDController,
    PIDResult,
    PurePythonPID,
    get_backend_name,
    is_c_backend_available,
)

__all__ = [
    "DerivMode",
    "PIDController",
    "PIDResult",
    "PurePythonPID",
    "get_backend_name",
    "is_c_backend_available",
]
__version__ = "0.2.0"
