#!/usr/bin/env python3
"""Generate geodetic waypoint coordinates for the small local FT-002 square."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from px4_flight_test.coordinates import north_east_offset_to_lat_lon

DEFAULT_POINTS = (
    ("START", 0.0, 0.0),
    ("WP1", 20.0, 0.0),
    ("WP2", 20.0, 20.0),
    ("WP3", 0.0, 20.0),
    ("WP4", 0.0, 0.0),
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Convert the FT-002 local N/E square offsets to nearby "
            "QGroundControl latitude/longitude coordinates."
        )
    )
    parser.add_argument("--home-lat", type=float, required=True)
    parser.add_argument("--home-lon", type=float, required=True)
    parser.add_argument("--altitude", type=float, default=8.0)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/FT-002/waypoints.csv"),
    )
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "waypoint",
                "north_offset_m",
                "east_offset_m",
                "latitude_deg",
                "longitude_deg",
                "relative_altitude_m",
            ]
        )
        for name, north_m, east_m in DEFAULT_POINTS:
            latitude, longitude = north_east_offset_to_lat_lon(
                args.home_lat, args.home_lon, north_m, east_m
            )
            writer.writerow(
                [
                    name,
                    north_m,
                    east_m,
                    f"{latitude:.9f}",
                    f"{longitude:.9f}",
                    args.altitude,
                ]
            )

    print(f"Wrote {len(DEFAULT_POINTS)} waypoints to {args.output}")
    print("Check the home/reference and altitude frame in QGroundControl before use.")


if __name__ == "__main__":
    main()
