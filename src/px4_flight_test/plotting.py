"""Engineering plot generation for one analysed run."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Select a non-interactive backend for batch processing and CI.
plt.switch_backend("Agg")


def generate_plots(
    position: pd.DataFrame,
    attitude: pd.DataFrame | None,
    rates: pd.DataFrame | None,
    output_dir: str | Path,
) -> list[Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(position["east_m"], position["north_m"], label="Measured")
    ax.plot(
        position["east_setpoint_m"], position["north_setpoint_m"],
        linestyle="--", label="Position setpoint"
    )
    ax.set_xlabel("East position (m)")
    ax.set_ylabel("North position (m)")
    ax.set_title("Local horizontal trajectory")
    ax.axis("equal")
    ax.grid(True, alpha=0.3)
    ax.legend()
    path = output / "trajectory_north_east.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)
    created.append(path)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(position["time_s"], position["altitude_m"], label="Measured altitude")
    ax.plot(
        position["time_s"], position["altitude_setpoint_m"],
        linestyle="--", label="Altitude setpoint"
    )
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Relative altitude (m)")
    ax.set_title("Altitude response")
    ax.grid(True, alpha=0.3)
    ax.legend()
    path = output / "altitude_tracking.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)
    created.append(path)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(position["time_s"], position["horizontal_error_m"])
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Error (m)")
    ax.set_title("Horizontal position tracking error")
    ax.grid(True, alpha=0.3)
    path = output / "horizontal_tracking_error.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)
    created.append(path)

    if attitude is not None:
        fig, ax = plt.subplots(figsize=(10, 5))
        for column, label in (
            ("roll_rad", "Roll"), ("pitch_rad", "Pitch"), ("yaw_rad", "Yaw")
        ):
            ax.plot(attitude["time_s"], np.degrees(attitude[column]), label=label)
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Angle (deg)")
        ax.set_title("Attitude history")
        ax.grid(True, alpha=0.3)
        ax.legend()
        path = output / "attitude_response.png"
        fig.tight_layout()
        fig.savefig(path, dpi=160)
        plt.close(fig)
        created.append(path)

    if rates is not None:
        fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
        channels = (
            ("p_rad_s", "p_sp_rad_s", "Roll rate"),
            ("q_rad_s", "q_sp_rad_s", "Pitch rate"),
            ("r_rad_s", "r_sp_rad_s", "Yaw rate"),
        )
        for axis, (measured, target, label) in zip(axes, channels, strict=True):
            axis.plot(rates["time_s"], rates[measured], label="Measured")
            axis.plot(rates["time_s"], rates[target], linestyle="--", label="Setpoint")
            axis.set_ylabel(f"{label} (rad/s)")
            axis.grid(True, alpha=0.3)
            axis.legend()
        axes[-1].set_xlabel("Time (s)")
        fig.suptitle("Body angular-rate response")
        fig.tight_layout()
        path = output / "angular_rate_response.png"
        fig.savefig(path, dpi=160)
        plt.close(fig)
        created.append(path)
    return created
