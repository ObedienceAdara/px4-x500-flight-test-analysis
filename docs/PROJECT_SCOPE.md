# Project scope

## Problem

Simulation flights produce telemetry, but visual inspection alone does not provide a reproducible assessment of command tracking and dynamic response. This project defines repeatable PX4 X500 SITL tests and a Python pipeline for checking, synchronising and analysing ULog records.

## Objective

Develop a repeatable workflow connecting test definition, simulation execution, flight-log capture, quantitative analysis, run comparison and technical reporting.

## In scope

- PX4 v1.17.0 SITL with the Gazebo X500 model.
- Repeatable altitude and horizontal waypoint missions.
- ULog inspection and extraction.
- Position, altitude, attitude and angular-rate analysis.
- Defined time-domain response metrics.
- Repeated trials and a controlled cruise-speed comparison.
- Automated plots and report generation.

## Out of scope for the initial release

- Physical UAV testing or flight certification.
- Changes to PX4 flight-control algorithms.
- Development of a new autopilot.
- Hardware-in-the-loop testing.
- Real sensor calibration or independent ground-truth validation.
- Generalisation of X500 results to another airframe.
- Obstacle avoidance, SLAM or perception evaluation.

## Evidence status

This repository begins as a prepared software scaffold. No actual PX4 X500 ULog is included and no SITL flight campaign has been completed. A successful offline Python test suite only verifies the analysis code against synthetic inputs.
