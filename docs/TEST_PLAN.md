# Test plan

## General controls

For every run, record test ID/run ID, UTC date/time, PX4 version and commit, Gazebo version, vehicle and world, simulation speed, mission filename/hash, parameter snapshot, ULog filename/hash, operator notes and deviations.

The same vehicle, world, mission, initial conditions and environment must be used within a comparison unless a variable is explicitly under study.

## FT-000 — Integration and logger smoke test

**Objective:** verify PX4/Gazebo startup, X500 availability, basic takeoff/hover/landing and logging.

**Acceptance:** startup completes, the smoke-test sequence completes, a ULog is saved and its topics can be inspected. This is an integration check, not a performance benchmark.

## FT-001 — Altitude step response

**Objective:** evaluate vertical tracking around defined altitude setpoint changes.

**Planned sequence:** take off to 5 m; hold; command 8 m; hold; return to 5 m; land. Use the same hold duration and mission for each repetition.

**Metrics:** vertical RMSE, mean signed error, 95th percentile absolute error, step overshoot and settling time.

**Cautions:** determine setpoint step times from the recorded setpoint data. Do not calculate one overshoot value across an entire mission. Confirm altitude = -NED z.

## FT-002 — Horizontal square-waypoint tracking

**Objective:** quantify horizontal position tracking on a repeatable square path.

**Planned path:** local N/E offsets (0,0), (20,0), (20,20), (0,20), (0,0) metres at 8 m relative altitude. Confirm how the exported QGroundControl mission represents these points and its altitude reference.

**Repetitions:** three valid baseline runs.

**Metrics:** horizontal RMSE, mean error, 95th percentile, maximum error, vertical RMSE, measured path length, flight duration and available attitude/rate statistics.

## FT-003 — Cruise-speed comparison

**Objective:** compare the FT-002 mission under two MPC_XY_CRUISE profiles: 3 m/s and 5 m/s.

**Repetitions:** three valid runs per condition.

**Controlled variables:** identical mission file/hash, vehicle, world, PX4 commit, Gazebo version, simulation speed, altitude, initial setup and all other parameters.

**Independent variable:** MPC_XY_CRUISE only.

**Important:** verify that the mission contains no explicit speed command that supersedes this parameter. Confirm the value on PX4 before every run and preserve a parameter snapshot.

## FT-004 — Disturbance response (deferred)

A windy-world investigation may be added after the baseline campaign. A world name alone is not a quantitative wind specification. Record the actual wind model and parameters before treating this as a controlled disturbance experiment.

## Valid-run decision

Exclude a run from a performance comparison only for a documented reason, such as incomplete mission, missing core topics, invalid position state, recording failure or uncontrolled configuration change. Preserve excluded-run manifests and explain the reason. Never silently discard inconvenient results.
