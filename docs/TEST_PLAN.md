# Test plan

## General controls

For every run, record:

- Test ID and run ID.
- UTC date/time.
- PX4 version and full Git commit.
- Gazebo version, vehicle and world.
- Simulation speed factor.
- Mission filename and SHA-256.
- QGroundControl home/reference coordinates and altitude convention.
- PX4 local-position reference (latitude/longitude/altitude) when available.
- Parameter snapshot and any changes.
- ULog filename and SHA-256.
- Operator notes and deviations.

The same vehicle, world, mission, initial conditions and environment must be used within a comparison unless a variable is explicitly under study.

## FT-000 — Integration and logger smoke test

**Objective:** verify PX4/Gazebo startup, X500 availability, basic takeoff/hover/landing and logging.

**Acceptance:** startup completes, the smoke-test sequence completes, a ULog is saved and its topics can be inspected. This is an integration check, not a performance benchmark.

## FT-001 — Altitude step response

**Objective:** evaluate vertical tracking around defined altitude setpoint changes.

**Planned sequence:** take off to 5 m relative altitude; hold; command 8 m relative altitude at the same horizontal reference; hold; return to 5 m; land. Use identical hold durations and mission geometry for each repetition.

**Metrics:** vertical RMSE, mean signed error, 95th percentile absolute error, step overshoot and settling time.

**Cautions:** determine step times from the recorded setpoint signal. Do not calculate one overshoot value across an entire mission. Confirm altitude = -NED z. Confirm the mission's altitude frame is relative to home, and check that the PX4 local-position reference is consistent.

## FT-002 — Horizontal square-waypoint tracking

**Objective:** quantify horizontal position tracking on a repeatable square path.

**Planned local path:** N/E offsets (0,0), (20,0), (20,20), (0,20), (0,0) metres at 8 m relative altitude.

**Mission-coordinate requirement:** QGroundControl mission waypoints are geodetic latitude/longitude coordinates, not local N/E coordinates. Select and record a fixed home/reference latitude and longitude. Convert the proposed small N/E offsets to nearby geodetic waypoints using a WGS-84 local tangent-plane calculation (or GeographicLib), then export and inspect the .plan file. Do not type N/E offsets into latitude/longitude fields. During the first run, compare the resulting PX4 local position setpoints with the intended local square and document the relationship between the QGC home position and PX4 local-position reference.

**Repetitions:** three valid baseline runs using the identical mission file and home/reference setup.

**Metrics:** horizontal RMSE, mean error, 95th percentile, maximum error, vertical RMSE, measured path length, flight duration and available attitude/rate statistics.

## FT-003 — Cruise-speed comparison

**Objective:** compare the FT-002 mission under two MPC_XY_CRUISE profiles: 3 m/s and 5 m/s.

**Repetitions:** three valid runs per condition.

**Controlled variables:** identical mission file/hash, home/reference coordinates, vehicle, world, PX4 commit, Gazebo version, simulation speed, altitude, initial setup and all other parameters.

**Independent variable:** MPC_XY_CRUISE only.

**Important:** verify the mission contains no explicit speed command that supersedes this parameter. Confirm the value on PX4 before every run and preserve a parameter snapshot.

## FT-004 — Disturbance response (deferred)

A windy-world investigation may be added after the baseline campaign. A world name alone is not a quantitative wind specification. Record the actual wind model and parameters before treating this as a controlled disturbance experiment.

## Valid-run decision

Exclude a run from a performance comparison only for a documented reason, such as incomplete mission, missing core topics, invalid position state, recording failure or uncontrolled configuration change. Preserve excluded-run manifests and explain the reason. Never silently discard inconvenient results.
