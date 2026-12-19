# Mission files

QGroundControl mission files are created and exported during SITL execution. They are not fabricated in this scaffold.

Planned mission files:

- altitude-step.plan — FT-001 vertical response sequence.
- x500-square-20m.plan — FT-002 and FT-003 horizontal square mission.

When exporting a mission:

1. Keep the mission in the local-frame / relative-altitude convention selected for the test.
2. Verify takeoff, waypoint and landing commands in QGroundControl.
3. Ensure the mission contains no speed-change command when FT-003 is intended to test MPC_XY_CRUISE.
4. Copy the exported .plan file here.
5. Compute and record its SHA-256 hash for every run.

Do not commit a mission until its contents have been inspected and frame/altitude assumptions documented.
