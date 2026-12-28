#define PIDDY_BUILD_SHARED
#include "piddy.h"

#include <math.h>

static piddy_real_t pid_clamp(piddy_real_t val, piddy_real_t lo, piddy_real_t hi) {
    if (lo <= hi) {
        if (val < lo) return lo;
        if (val > hi) return hi;
    }
    return val;
}

static int pid_is_finite(piddy_real_t val) {
    return isfinite((double)val);
}

PIDDY_API void pid_init(
    pid_ctrl_t *pid,
    piddy_real_t kp,
    piddy_real_t ki,
    piddy_real_t kd,
    piddy_real_t out_min,
    piddy_real_t out_max,
    piddy_real_t tau
) {
    if (pid == NULL) {
        return;
    }
    pid->kp = kp;
    pid->ki = ki;
    pid->kd = kd;
    pid->out_min = out_min;
    pid->out_max = out_max;
    pid->tau = tau;
    pid->deriv_mode = PID_DERIV_ON_MEASUREMENT;
    pid_reset(pid);
}

PIDDY_API void pid_set_deriv_mode(pid_ctrl_t *pid, pid_deriv_mode_t mode) {
    if (pid == NULL) {
        return;
    }
    pid->deriv_mode = mode;
}

PIDDY_API void pid_reset(pid_ctrl_t *pid) {
    if (pid == NULL) {
        return;
    }
    pid->integral = (piddy_real_t)0.0;
    pid->prev_measurement = (piddy_real_t)0.0;
    pid->prev_error = (piddy_real_t)0.0;
    pid->prev_deriv = (piddy_real_t)0.0;
    pid->last_output = (piddy_real_t)0.0;
    pid->last_p = (piddy_real_t)0.0;
    pid->last_i = (piddy_real_t)0.0;
    pid->last_d = (piddy_real_t)0.0;
    pid->initialized = 0;
}

PIDDY_API piddy_real_t pid_update(
    pid_ctrl_t *pid,
    piddy_real_t setpoint,
    piddy_real_t measurement,
    piddy_real_t dt
) {
    return pid_update_with_terms(pid, setpoint, measurement, dt, NULL, NULL, NULL);
}

PIDDY_API piddy_real_t pid_update_with_terms(
    pid_ctrl_t *pid,
    piddy_real_t setpoint,
    piddy_real_t measurement,
    piddy_real_t dt,
    piddy_real_t *p_term_out,
    piddy_real_t *i_term_out,
    piddy_real_t *d_term_out
) {
    if (pid == NULL) {
        return (piddy_real_t)0.0;
    }

    if (dt <= (piddy_real_t)0.0 || !pid_is_finite(dt) ||
        !pid_is_finite(setpoint) || !pid_is_finite(measurement)) {
        if (p_term_out != NULL) *p_term_out = pid->last_p;
        if (i_term_out != NULL) *i_term_out = pid->last_i;
        if (d_term_out != NULL) *d_term_out = pid->last_d;
        return pid->last_output;
    }

    piddy_real_t error = setpoint - measurement;

    /* Proportional term */
    piddy_real_t p_term = pid->kp * error;

    /* Derivative term */
    piddy_real_t raw_deriv = (piddy_real_t)0.0;
    if (pid->initialized) {
        if (pid->deriv_mode == PID_DERIV_ON_MEASUREMENT) {
            raw_deriv = -(measurement - pid->prev_measurement) / dt;
        } else {
            raw_deriv = (error - pid->prev_error) / dt;
        }
    }

    piddy_real_t filtered_deriv = raw_deriv;
    if (pid->tau > (piddy_real_t)0.0) {
        piddy_real_t alpha = dt / (pid->tau + dt);
        if (pid->initialized) {
            filtered_deriv = pid->prev_deriv + alpha * (raw_deriv - pid->prev_deriv);
        } else {
            filtered_deriv = (piddy_real_t)0.0;
        }
    }

    piddy_real_t d_term = pid->kd * filtered_deriv;

    /* Candidate integral update (conditional integration anti-windup) */
    piddy_real_t candidate_integral = pid->integral + error * dt;
    piddy_real_t i_term_candidate = pid->ki * candidate_integral;
    piddy_real_t u_unclamped = p_term + i_term_candidate + d_term;

    int saturated_high = (u_unclamped > pid->out_max);
    int saturated_low = (u_unclamped < pid->out_min);

    int windup_pos = saturated_high && (pid->ki * error > (piddy_real_t)0.0);
    int windup_neg = saturated_low && (pid->ki * error < (piddy_real_t)0.0);

    if (!(windup_pos || windup_neg)) {
        pid->integral = candidate_integral;
    }

    piddy_real_t i_term = pid->ki * pid->integral;
    piddy_real_t output = pid_clamp(p_term + i_term + d_term, pid->out_min, pid->out_max);

    pid->prev_measurement = measurement;
    pid->prev_error = error;
    pid->prev_deriv = filtered_deriv;
    pid->last_output = output;
    pid->last_p = p_term;
    pid->last_i = i_term;
    pid->last_d = d_term;
    pid->initialized = 1;

    if (p_term_out != NULL) *p_term_out = p_term;
    if (i_term_out != NULL) *i_term_out = i_term;
    if (d_term_out != NULL) *d_term_out = d_term;
    return output;
}
