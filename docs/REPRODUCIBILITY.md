# Reproducibility

Every analysed run needs enough metadata for another person to identify the software, simulation, mission and parameters that produced it.

## Required run manifest

Record run_id, test_id, UTC date/time, operator, PX4 version and commit, Gazebo version, vehicle, world, speed factor, host OS/WSL version, mission filename and SHA-256, parameter export/values, ULog filename and SHA-256, test outcome and deviations.

Use reports/templates/run-manifest.yaml as a starting point.

## Raw-data policy

Raw ULog files are immutable evidence. Keep them under data/raw locally. Do not rewrite or clean them. Store derived CSV and plots separately under data/processed or results.

Raw logs are excluded from Git by default. Share selected files only after checking size and content; a GitHub release asset or external research-data archive may be more appropriate for large logs.

## Environment lock

After installing and testing the project on the actual laptop, create:

```bash
python -m pip freeze > requirements-lock.txt
```

Review and commit the lock only when it represents a successfully tested environment. A generated lock file is intentionally ignored by the initial scaffold.

## Repeated runs

Use identical test configurations and mission files within each comparison. Record the mission hash and parameter snapshot per run. If a PX4 restart resets a parameter, reapply and verify it before the next run.
