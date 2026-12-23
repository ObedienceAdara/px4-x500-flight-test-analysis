# Limitations and evidence boundaries

## Current repository status

This repository is a prepared scaffold. No actual PX4 X500 ULog is included and no SITL flight campaign has been completed for this repository.

## Simulation limitations

- Gazebo X500 is a simulated model; its results do not validate another airframe.
- PX4 estimates are not independent ground truth.
- SITL does not assess real sensor bias, vibration, EMI, wiring, battery ageing, motor/ESC thermal behaviour or payload integration.
- Simulation success does not establish airworthiness or operational safety.

## Analysis limitations

- Topic and field availability must be verified against actual ULog recordings.
- Interpolation choices can affect metrics; no extrapolation or bridging of long invalid gaps is allowed.
- Euler-angle representations have known singularities and wrapping issues.
- Step-response detection depends on identifiable setpoint steps and must be reviewed.
- Three repetitions support descriptive comparisons, not strong statistical inference.
- An absent or invalid signal means the corresponding metric is unavailable.

## Future validation

After the initial workflow is stable, consider independent truth/ground-truth comparisons within simulation, wind and disturbance repeatability, sensitivity to PX4 parameter changes, controller/estimator status analysis, larger repeated campaigns and hardware-in-the-loop or supervised physical tests only when appropriate equipment, permissions and safety procedures are available.
