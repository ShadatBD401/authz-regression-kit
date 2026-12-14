"""Command-line interface."""
import argparse
import sys

from .openapi import generate_cases, write_cases
from .report import write_html_report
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
    run.add_argument("--html-report", help="optional standalone HTML report path")

    importer = sub.add_parser(
        "generate-openapi", help="generate YAML cases from annotated OpenAPI 3.x operations"
    )
    importer.add_argument("spec", help="OpenAPI 3.0/3.1 YAML or JSON document")
    importer.add_argument("--output", default="authz-cases.generated.yaml")

    args = parser.parse_args()
    try:
        if args.command == "generate-openapi":
            cases = generate_cases(args.spec)
            write_cases(cases, args.output)
            print(f"Generated {len(cases)} case(s): {args.output}")
            return

        results = run_cases(args.config, args.base_url, set(args.allow_host))
        for item in results:
            state = "PASS" if item.passed else "FAIL"
            actual = "no response" if item.actual_status is None else str(item.actual_status)
            suffix = (
                f"; header mismatches: {', '.join(item.header_failures)}"
                if item.header_failures else ""
            )
            print(f"[{state}] {item.case_id}: expected={item.expected_status}, "
                  f"actual={actual} — {item.message}{suffix}")
        write_json_report(results, args.json_report)
        print(f"JSON report: {args.json_report}")
        if args.html_report:
            write_html_report(results, args.html_report)
            print(f"HTML report: {args.html_report}")
        sys.exit(0 if all(item.passed for item in results) else 1)
    except (ValueError, OSError) as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
