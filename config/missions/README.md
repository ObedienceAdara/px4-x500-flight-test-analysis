# Mission files

QGroundControl mission files are created and exported during SITL execution. They are not fabricated in this scaffold.

Planned mission files:

- `altitude-step.plan` — FT-001 vertical response sequence.
- `x500-square-20m.plan` — FT-002 and FT-003 horizontal square mission.

## Important: QGroundControl uses geodetic waypoints

The FT-002 test is specified in local North/East offsets because PX4's local-position telemetry is expressed in the NED frame. QGroundControl mission waypoints, however, are stored as global geodetic latitude/longitude coordinates with an altitude reference.

Do not enter local N/E metre offsets into latitude/longitude fields.

For the small 20 m test area, choose and record a fixed home/reference coordinate `(lat0, lon0)`. The local-offset targets can be converted to nearby geodetic points using a WGS-84 local tangent approximation:

```text
lat = lat0 + (north_m / 6378137.0) * (180 / pi)
lon = lon0 + (east_m / (6378137.0 * cos(lat0_rad))) * (180 / pi)
```

Here `lat0_rad` is the reference latitude in radians. This approximation is intended only for the small local test area; a geodesic implementation such as GeographicLib can be used for a more rigorous conversion. Record the exact coordinates written to the exported QGC plan.

After the first mission run, inspect PX4's local-position reference fields (where present) and compare the recorded local setpoints with the intended N/E route. Verify the QGC home position, local estimator origin and altitude convention before accepting the mission geometry.

## Export procedure

1. Set a repeatable QGroundControl home/reference location for the SITL test.
2. Create the takeoff, waypoint and landing commands.
3. Use the same relative-altitude convention for every waypoint.
4. Ensure the mission contains no speed-change command when FT-003 is intended to test `MPC_XY_CRUISE`.
5. Export the `.plan` file and inspect its contents.
6. Copy the exact file into this directory.
7. Compute and record its SHA-256 hash for every test run.

Do not commit a mission until its geodetic points, altitude frame and relation to PX4's local reference have been checked.
