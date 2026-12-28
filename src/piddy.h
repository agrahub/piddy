#ifndef PIDDY_H
#define PIDDY_H

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * Configurable floating-point precision macro.
 * Override at compile time with e.g. -DPIDDY_REAL=float for MCUs without
 * a double-precision FPU (such as STM32 Cortex-M3 / Arduino).
 */
#ifndef PIDDY_REAL
#define PIDDY_REAL double
#endif

typedef PIDDY_REAL piddy_real_t;

/* Shared library export macro for Windows DLLs and POSIX .so */
#if defined(_WIN32) || defined(__CYGWIN__)
  #if defined(PIDDY_BUILD_SHARED)
    #define PIDDY_API __declspec(dllexport)
  #else
    #define PIDDY_API
  #endif
#else
  #define PIDDY_API
#endif

/**
 * Derivative calculation mode.
 */
typedef enum {
    PID_DERIV_ON_MEASUREMENT = 0, /* Default: avoids derivative kick on setpoint steps */
    PID_DERIV_ON_ERROR = 1        /* Textbook: differentiates error e(t) = r(t) - y(t) */
} pid_deriv_mode_t;

/**
 * PID controller configuration and internal state.
 * Zero dynamic allocation; caller owns storage.
 */
typedef struct {
    /* Gains */
    piddy_real_t kp;
    piddy_real_t ki;
    piddy_real_t kd;

    /* Output saturation limits */
    piddy_real_t out_min;
    piddy_real_t out_max;

    /* 1st-order low-pass derivative filter time constant (<= 0 disables filter) */
    piddy_real_t tau;

    /* Derivative mode */
    pid_deriv_mode_t deriv_mode;

    /* Internal state */
    piddy_real_t integral;
    piddy_real_t prev_measurement;
    piddy_real_t prev_error;
    piddy_real_t prev_deriv;
    piddy_real_t last_output;
    piddy_real_t last_p;
    piddy_real_t last_i;
    piddy_real_t last_d;
    int initialized;
} pid_ctrl_t;

/**
 * Initialize a PID controller instance with parallel-form gains and limits.
 * Defaults to PID_DERIV_ON_MEASUREMENT.
 */
PIDDY_API void pid_init(
    pid_ctrl_t *pid,
    piddy_real_t kp,
    piddy_real_t ki,
    piddy_real_t kd,
    piddy_real_t out_min,
    piddy_real_t out_max,
    piddy_real_t tau
);

/**
 * Configure derivative calculation mode.
 */
PIDDY_API void pid_set_deriv_mode(pid_ctrl_t *pid, pid_deriv_mode_t mode);

/**
 * Reset internal integrator, derivative, and history states for bumpless restart.
 */
PIDDY_API void pid_reset(pid_ctrl_t *pid);

/**
 * Execute one discrete PID update step.
 *
 * Parallel form: u = kp*e + ki*integral + kd*d_filtered
 * Anti-windup:   Conditional integration (clamping)
 * Invalid dt:    If dt <= 0 or non-finite, returns last_output safely without NaN/Inf.
 */
PIDDY_API piddy_real_t pid_update(
    pid_ctrl_t *pid,
    piddy_real_t setpoint,
    piddy_real_t measurement,
    piddy_real_t dt
);

/** Execute an update and optionally write the resulting P, I, and D terms. */
PIDDY_API piddy_real_t pid_update_with_terms(
    pid_ctrl_t *pid,
    piddy_real_t setpoint,
    piddy_real_t measurement,
    piddy_real_t dt,
    piddy_real_t *p_term,
    piddy_real_t *i_term,
    piddy_real_t *d_term
);

#ifdef __cplusplus
}
#endif

#endif /* PIDDY_H */
