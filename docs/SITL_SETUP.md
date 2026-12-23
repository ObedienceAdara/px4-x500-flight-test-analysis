# PX4 SITL setup

This procedure targets the existing local environment: Ubuntu 24.04 under WSL2, PX4 v1.17.0, Gazebo Sim 8.x and the X500 target. Re-check the actual installed versions before executing a campaign.

## 1. Record the environment

```bash
cd ~/PX4-Autopilot
git describe --tags --always --dirty
git rev-parse HEAD
git status --short
gz sim --version
python3 --version
df -h
```

Record the full PX4 commit SHA, Gazebo version, Ubuntu version, WSL details and available memory in the run manifest.

## 2. Start the X500

Graphical mode:

```bash
cd ~/PX4-Autopilot
make px4_sitl gz_x500
```

Headless mode for repeatable experiments on resource-constrained systems:

```bash
cd ~/PX4-Autopilot
HEADLESS=1 PX4_SIM_SPEED_FACTOR=1.0 make px4_sitl gz_x500
```

Keep the simulation speed factor fixed within a comparison campaign. Start with 1.0.

## 3. Basic smoke test

At the PX4 shell, inspect:

```text
commander status
logger status
listener vehicle_local_position
```

Stop the listener with Ctrl+C. Perform a short takeoff, hover and landing using the available PX4 shell commands or QGroundControl.

Do not proceed until the vehicle can launch, execute the smoke test and produce a ULog.

## 4. Locate ULog files

```bash
cd ~/PX4-Autopilot
find build/px4_sitl_default/rootfs -type f -name "*.ulg" -printf '%T@ %p\n' | sort -nr | head -10
```

Copy the original log into the ignored data/raw directory. Do not modify or overwrite it.

## 5. Logging configuration

First inspect the default log. Use logger status, ulog_info and the project's inspect command to determine which topics are already recorded.

PX4 logging configuration differs across releases. Do not copy a logger_topics.txt configuration from another PX4 version without checking the v1.17 documentation and the actual SITL filesystem. A custom topic list may replace the default topic set rather than simply append to it. Preserve the default data needed for diagnostics.

If additional topics are required, consult the PX4 v1.17 logger documentation and validate the resulting ULog before starting a comparative campaign.

## 6. Create the analysis environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest -q
```

## 7. QGroundControl

Connect QGroundControl to the simulated vehicle. Confirm telemetry before planning or uploading missions. Under WSL2, Windows/WSL UDP routing and discovery may require troubleshooting; do not interpret a QGroundControl connection problem as a PX4 dynamics problem.

Create and export FT-001 and FT-002 mission files only after checking coordinate frame, altitude reference, waypoint acceptance and landing behaviour.

## 8. Resource management

The host system has limited integrated graphics capability. Use the Gazebo GUI for initial setup and visual inspection; use headless mode for repeated data campaigns when supported by the installed PX4/Gazebo combination. Monitor WSL memory and disk usage. Do not run multiple SITL instances concurrently in the first campaign.
