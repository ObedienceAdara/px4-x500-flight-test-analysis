# ULog data dictionary

The field names below are expected PX4 topic concepts. The exact ULog representation must be checked against an actual v1.17 recording; vector fields may be exposed as a vector column or indexed columns such as q[0].

## Core topics

| Topic | Intended fields | Use |
|---|---|---|
| vehicle_local_position | timestamp, x, y, z, vx, vy, vz, xy_valid, z_valid | Measured local state and validity |
| vehicle_local_position_setpoint | timestamp, x, y, z, vx, vy, vz | Local position/velocity reference |
| vehicle_attitude | timestamp, q | Quaternion attitude |
| vehicle_angular_velocity | timestamp, xyz | Measured body angular velocity |
| vehicle_rates_setpoint | timestamp, roll, pitch, yaw | Desired body angular rates |

## Recommended context topics

| Topic | Use |
|---|---|
| vehicle_status | Vehicle state/mode context |
| vehicle_land_detected | Landing state context |
| vehicle_attitude_setpoint | Desired attitude, where recorded |
| vehicle_local_position validity flags | Filter invalid estimate samples |

## Coordinate and reference conventions

- PX4 local position is NED: x north, y east, z down.
- Relative altitude is calculated as -z when the local origin is the reference.
- QGroundControl waypoint coordinates are global geodetic latitude/longitude; they are not local N/E metre offsets.
- Where present in the logged `vehicle_local_position` topic, `ref_lat`, `ref_lon` and `ref_alt` describe the local-position reference. Inspect the actual log before assuming these fields exist.
- The QGC home coordinate and PX4 local estimator reference must be recorded and their relationship checked before interpreting a local-NED waypoint trajectory.
- `vehicle_attitude.q` is a quaternion with Hamilton ordering (w, x, y, z).
- `vehicle_angular_velocity.xyz` is a body-frame FRD angular-rate vector in rad/s.
- Rate setpoints are expected in rad/s.
- ULog timestamps are normally microseconds relative to boot; convert to seconds and use one common time origin for alignment.

## Verification rule

Do not hard-code an assumption merely because it appears here. Inspect each real log with the `inspect` command before relying on field names or topic instances.
