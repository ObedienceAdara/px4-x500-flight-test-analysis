# Mission files

QGroundControl mission files are created and exported during SITL execution. They are not fabricated in this scaffold.

Planned mission files:

- `altitude-step.plan` — FT-001 vertical response sequence.
- `x500-square-20m.plan` — FT-002 and FT-003 horizontal square mission.

## Important: QGroundControl uses geodetic waypoints

The FT-002 test is specified in local North/East offsets because PX4 local-position telemetry is expressed in the NED frame. QGroundControl mission waypoints, however, are stored as global geodetic latitude/longitude coordinates with an altitude reference.

Do not enter local N/E metre offsets into latitude/longitude fields.

Select and record a fixed home/reference coordinate `(lat0, lon0)`. The small local offsets can be converted to nearby geodetic points with the included helper:

```bash
python scripts/generate_waypoint_coordinates.py \
  --home-lat <HOME_LATITUDE_DEG> \
  --home-lon <HOME_LONGITUDE_DEG> \
  --altitude 8.0 \
  --output results/FT-002/waypoints.csv
```

The helper uses a first-order WGS-84 local tangent approximation, suitable for the 20 m test area. It is not a survey-grade geodesic solver and must not be used for long routes.

After the first mission run, inspect PX4 local-position reference fields where available and compare the recorded local position/setpoints with the intended N/E route. Verify the QGC home position, local estimator origin and altitude convention before accepting the mission geometry.

## Export procedure

1. Set a repeatable QGroundControl home/reference location for the SITL test.
2. Generate or calculate the corresponding global waypoint coordinates.
3. Create the takeoff, waypoint and landing commands in QGroundControl.
4. Use the same relative-altitude convention for every waypoint.
5. Ensure the mission contains no speed-change command when FT-003 is intended to test `MPC_XY_CRUISE`.
6. Export the `.plan` file and inspect its contents.
7. Copy the exact file into this directory.
8. Compute and record its SHA-256 hash for every test run.

Do not commit a mission until its geodetic points, altitude frame and relation to PX4's local reference have been checked.
