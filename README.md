# PX4 X500 Software-in-the-Loop Flight-Test Data Analysis and Performance Evaluation

A reproducible, simulation-based flight-test and log-analysis workflow for the PX4 X500 quadrotor. The project is designed to evaluate position tracking, altitude response, attitude behaviour and angular-rate response from PX4 ULog recordings.

> **Status: prepared scaffold — PX4/Gazebo integration and flight experiments are pending.**
>
> This repository contains the initial analysis package, metric implementations, synthetic-data unit tests, experiment templates and procedures. No PX4 X500 flight logs have yet been collected for this project, so no real SITL performance results are claimed.

## Objectives

1. Define repeatable PX4 X500 Software-in-the-Loop (SITL) test cases.
2. Record PX4 internal telemetry in ULog format.
3. Inspect and validate log topics, fields, timestamps and data coverage.
4. Align measured states with PX4 setpoints without extrapolating across invalid gaps.
5. Calculate tracking and time-response metrics.
6. Compare repeated runs and documented parameter configurations.
7. Generate reproducible plots and engineering reports.

## Planned system

- **Autopilot:** PX4 Autopilot v1.17.0 (the version already installed in the development environment).
- **Vehicle:** Gazebo X500 (gz_x500).
- **Simulator:** Gazebo Sim 8.x; the previously reported local version is 8.15.
- **Ground station / mission authoring:** QGroundControl.
- **Log format:** PX4 ULog.
- **Log parser:** pyulog.
- **Analysis:** Python, NumPy, pandas and Matplotlib.

The exact PX4 Git commit, Gazebo version, operating-system details, parameter values and mission-file hashes must be captured during execution. The stated local versions are setup targets, not yet re-verified by this repository.

## Current implementation status

| Area | Status |
|---|---|
| Project structure and documentation | Prepared |
| Experiment configuration templates | Prepared |
| ULog reader and topic inspection | Implemented; PX4-log integration pending |
| Log quality checks | Implemented; real-log validation pending |
| Position/setpoint synchronisation | Implemented; real-topic field verification pending |
| Position and altitude metrics | Implemented with synthetic unit tests |
| Quaternion attitude conversion | Implemented with synthetic unit tests |
| Angular-rate processing | Implemented; real-log field verification pending |
| Plot generation and JSON/Markdown reporting | Implemented; real-log output pending |
| PX4 SITL smoke test | Pending |
| FT-001 altitude-response campaign | Pending |
| FT-002 square-waypoint campaign | Pending |
| FT-003 cruise-speed comparison | Pending |
| MAVSDK campaign automation | Deferred until manual tests are reliable |

Offline tests exercise the analysis calculations using synthetic data. They do not verify PX4, Gazebo, X500 dynamics, ULog topic availability or flight-control performance.

## Repository layout

```text
config/         Campaign, test-case and parameter-profile templates
docs/           Scope, architecture, procedures, metrics and limitations
scripts/        Command-line entry points
src/            Python analysis package
tests/          Offline unit tests and synthetic fixtures
data/raw/       Original ULog recordings (not committed)
data/processed/ Extracted and aligned analysis data
results/        Per-run metrics, plots and machine-readable outputs
reports/        Engineering report templates and generated reports
```

## Installation

The project targets Python 3.10 or newer.

### 1. Clone

```bash
git clone https://github.com/ObedienceAdara/px4-x500-flight-test-analysis.git
cd px4-x500-flight-test-analysis
```

### 2. Create an environment

Ubuntu / WSL2:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Or install from requirements:

```bash
python -m pip install -r requirements.txt
```

After installation on the actual development machine, generate and review an environment-specific package lock:

```bash
python -m pip freeze > requirements-lock.txt
```

The lock file is deliberately not pre-generated: it must reflect packages actually installed and tested on the user's machine.

## Offline verification

```bash
pytest -q
```

These tests require no PX4 installation or ULog recording.

## Command-line usage

Inspect a ULog:

```bash
px4-flight-test inspect data/raw/FT-000/flight.ulg
```

Validate core and recommended topics:

```bash
px4-flight-test validate data/raw/FT-000/flight.ulg
```

Analyse a run:

```bash
px4-flight-test analyze data/raw/FT-002/R01/flight.ulg --output results/FT-002/R01
```

Compare previously generated metrics files:

```bash
px4-flight-test compare results/FT-003/A/metrics.json results/FT-003/B/metrics.json --output results/FT-003/comparison
```

Commands require a valid ULog acquired from a PX4 run. The repository does not contain fabricated flight logs or example performance results.

## First SITL integration check

On the machine containing the PX4 v1.17 development environment:

```bash
cd ~/PX4-Autopilot
git describe --tags --always --dirty
git rev-parse HEAD
gz sim --version
make px4_sitl gz_x500
```

Complete a short takeoff/hover/landing smoke test, then find the generated ULog:

```bash
find build/px4_sitl_default/rootfs -type f -name "*.ulg" -printf '%T@ %p\n' | sort -nr | head
```

Copy the original log into the ignored data/raw directory and inspect it before relying on field names or topic assumptions.

Detailed instructions are in [docs/SITL_SETUP.md](docs/SITL_SETUP.md) and [docs/TEST_PLAN.md](docs/TEST_PLAN.md).

## Test programme

| ID | Test | Main measurements |
|---|---|---|
| FT-000 | SITL integration and logger smoke test | Startup, takeoff/landing state, log availability and topic coverage |
| FT-001 | Altitude step response | Altitude error, overshoot and settling time |
| FT-002 | Horizontal square-waypoint tracking | Horizontal tracking error, path length, attitude and rate response |
| FT-003 | Cruise-speed comparison | Run-to-run metrics under two MPC_XY_CRUISE profiles |

Three repetitions per configuration are planned for the first comparative campaign. This is preliminary descriptive evidence, not a statistically powered study.

## Engineering boundaries

- This is **Software-in-the-Loop simulation**, not physical flight testing.
- PX4 is the autopilot under test; this project does not implement a new autopilot.
- Gazebo X500 results do not establish the performance of a Proforce aircraft.
- PX4 state estimates are not independent ground truth.
- A successful SITL run does not demonstrate airworthiness, operational safety or hardware reliability.
- Metrics are valid only when the required topics, fields, validity flags and time coverage are suitable.
- No flight-performance results are claimed until actual PX4 ULog recordings have been processed.

## Licence

This repository retains the existing **Apache License 2.0**. See [LICENSE](LICENSE).
