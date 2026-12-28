"""Piddy: Zero-dependency C99 PID controller with Python ctypes binding."""

from piddy.pid import (
    DerivMode,
    PIDController,
    PurePythonPID,
    get_backend_name,
    is_c_backend_available,
)

__all__ = [
    "DerivMode",
    "PIDController",
    "PurePythonPID",
    "get_backend_name",
    "is_c_backend_available",
]
__version__ = "0.1.0"
