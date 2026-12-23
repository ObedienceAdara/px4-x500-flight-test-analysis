# Data-quality rules

A performance number is not trustworthy unless its samples are suitable.

1. The ULog file exists, parses and has non-zero duration.
2. Core position and setpoint topics exist.
3. The selected topic instance is explicitly recorded.
4. Timestamp arrays are finite and ordered.
5. Duplicate timestamps are counted and reported.
6. Sample counts and median sampling interval are reported.
7. Actual and setpoint time coverage overlaps.
8. Local-position validity flags are applied when present.
9. NaN/Inf fields remain missing; they are not silently converted to zero.
10. Interpolation does not extrapolate or bridge long invalid gaps.
11. Quaternion samples are finite and have a norm close to one.
12. ULog dropout metadata is reported when available.
13. Mission completion is checked before interpreting a log as a full-mission result.

## Optional versus required topics

Position and position-setpoint data are core to position analysis. Attitude and angular-rate topics support additional metrics. If a recommended topic is missing, the tool should report that its metric is unavailable rather than inventing data.

## Validity flags

If xy_valid or z_valid is present in vehicle_local_position, use the relevant flag for the corresponding metric. If a flag is absent, report that validity could not be checked from that field; do not claim it passed.

## Exclusion

An invalid run remains part of the campaign record. Mark it invalid with a reason and preserve its manifest/log locally. Do not delete failed runs or hide anomalous results.
