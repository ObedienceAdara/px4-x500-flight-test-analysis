# Metric definitions

All metrics are calculated only over samples with valid, finite values and overlapping setpoint records. Every report must include valid-sample count and time coverage.

## Position tracking

Measured and commanded local positions are p = [x, y, z] and p_sp = [x_sp, y_sp, z_sp].

Horizontal error magnitude:

```text
e_xy = sqrt((x - x_sp)^2 + (y - y_sp)^2)
RMSE_xy = sqrt(mean(e_xy^2))
```

Also report mean, 95th percentile and maximum horizontal error.

## Altitude

For PX4 NED position, relative altitude is h = -z; altitude setpoint is h_sp = -z_sp.

Signed vertical error:

```text
e_h = h - h_sp
```

Report vertical RMSE, mean signed error, 95th percentile absolute error and maximum absolute error.

## Step response

Detect a candidate step when the finite altitude setpoint changes by at least a configured minimum magnitude. For each candidate, report initial altitude, target altitude, step magnitude, direction, maximum directional excursion, overshoot and settling time.

Overshoot is relative to the step magnitude and in the command direction. A non-positive or too-small step is not scored.

Settling uses a tolerance band:

```text
tol = max(absolute_tolerance_m, relative_tolerance * abs(step_magnitude))
```

Initial project defaults: absolute tolerance 0.2 m, relative tolerance 0.02, continuous dwell 2.0 s. These are analysis settings, not PX4 performance requirements. A response that does not remain inside the band for the dwell period is reported as unsettled.

## Attitude

Convert the Hamilton quaternion [w, x, y, z] to Euler roll, pitch and yaw for descriptive plots/statistics. Radians are retained internally; degrees may be used for plots. Euler angles have representation limitations and are not a replacement for quaternion comparison for large rotations.

## Angular rates

The measured FRD body angular-rate vector is compared with the corresponding roll/pitch/yaw rate setpoint when both exist and overlap. Report per-axis RMSE and maximum absolute error in rad/s.

## Trajectory

Measured path length is the sum of Euclidean distances between consecutive valid local-position samples. Do not bridge long time gaps or invalid intervals. Report the gap threshold and skipped-segment count.

## Repeated runs

For each configuration, report individual values plus mean, standard deviation, median, minimum and maximum. Three repetitions provide preliminary descriptive evidence only; do not claim statistical significance from this sample size.
