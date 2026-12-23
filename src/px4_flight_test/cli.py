"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from px4_flight_test.analysis import analyze_ulog
from px4_flight_test.comparison import compare_metrics
from px4_flight_test.quality import validate_topics
from px4_flight_test.ulog_reader import list_topics, load_ulog


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="px4-flight-test",
        description="Inspect, validate and analyse PX4 ULog recordings.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    inspect = sub.add_parser("inspect", help="List topics, instances, fields and sample counts.")
    inspect.add_argument("log", type=Path)

    validate = sub.add_parser("validate", help="Check core and recommended ULog topics.")
    validate.add_argument("log", type=Path)
    validate.add_argument("--output", type=Path)

    analyze = sub.add_parser("analyze", help="Analyse one ULog and generate results.")
    analyze.add_argument("log", type=Path)
    analyze.add_argument("--output", type=Path, required=True)
    analyze.add_argument("--max-gap-s", type=float, default=0.5)

    compare = sub.add_parser("compare", help="Compare multiple metrics JSON files.")
    compare.add_argument("metrics", nargs="+", type=Path)
    compare.add_argument("--output", type=Path, required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        if args.command == "inspect":
            print(json.dumps(list_topics(load_ulog(args.log)), indent=2))
        elif args.command == "validate":
            report = validate_topics(load_ulog(args.log))
            text = json.dumps(report, indent=2)
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(text + "\n", encoding="utf-8")
            print(text)
            if not report["core_pass"]:
                raise SystemExit(2)
        elif args.command == "analyze":
            result = analyze_ulog(args.log, args.output, args.max_gap_s)
            print(json.dumps(result, indent=2, allow_nan=False))
        elif args.command == "compare":
            frame = compare_metrics(args.metrics, args.output)
            print(frame.to_string(index=False))
    except SystemExit:
        raise
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
