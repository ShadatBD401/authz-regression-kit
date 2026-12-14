"""Command-line interface."""
import argparse
import sys

from .runner import run_cases, write_json_report


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="authz-kit",
        description="Run predefined authorization regression checks against an authorized API.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run YAML test cases")
    run.add_argument("config")
    run.add_argument("--base-url", required=True)
    run.add_argument("--allow-host", action="append", required=True,
                     help="exact allowed hostname; may be repeated")
    run.add_argument("--json-report", default="authz-report.json")
    args = parser.parse_args()

    try:
        results = run_cases(args.config, args.base_url, set(args.allow_host))
        for item in results:
            state = "PASS" if item.passed else "FAIL"
            actual = "no response" if item.actual_status is None else str(item.actual_status)
            print(f"[{state}] {item.case_id}: expected={item.expected_status}, "
                  f"actual={actual} — {item.message}")
        write_json_report(results, args.json_report)
        print(f"JSON report: {args.json_report}")
        sys.exit(0 if all(item.passed for item in results) else 1)
    except (ValueError, OSError) as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
