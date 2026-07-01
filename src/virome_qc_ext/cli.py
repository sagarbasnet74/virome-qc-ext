"""Command-line interface for virome-qc-ext."""

import argparse
import json
from pathlib import Path

from .expected_ranges import build_reference_profile, save_reference_profile
from .validator import validate_from_file
from .report_generator import generate_json_report


def main():
    parser = argparse.ArgumentParser(description="virome-qc-ext: Expected Range Reporting")
    subparsers = parser.add_subparsers(dest="command")

    # build command
    build_parser = subparsers.add_parser("build", help="Build reference profile from passports")
    build_parser.add_argument("passport_dir", type=Path, help="Directory of passport JSONs")
    build_parser.add_argument("profile", help="Profile name")
    build_parser.add_argument("-o", "--output", type=Path, default=Path("reference.json"), help="Output path")
    build_parser.add_argument("-z", "--z-score", type=float, default=2.0, help="Z-score for range width")

    # validate command
    validate_parser = subparsers.add_parser("validate", help="Validate a sample against reference")
    validate_parser.add_argument("passport", type=Path, help="Sample passport JSON")
    validate_parser.add_argument("reference", type=Path, help="Reference profile JSON")
    validate_parser.add_argument("-o", "--output", type=Path, default=Path("validation.json"), help="Output path")
    validate_parser.add_argument("--strict", action="store_true", help="Strict mode")

    args = parser.parse_args()

    if args.command == "build":
        ranges = build_reference_profile(args.passport_dir, args.profile, outlier_z=args.z_score)
        save_reference_profile(ranges, args.output)
        print(f"Built reference profile with {len(ranges)} metrics -> {args.output}")

    elif args.command == "validate":
        report = validate_from_file(args.passport, args.reference, strict_mode=args.strict)
        generate_json_report(report, args.output)
        print(f"Validation: {report.overall_status.value} -> {args.output}")
        for m in report.metrics_validated:
            status = m.status.value
            print(f"  {m.metric}: {m.value:.4f} [{m.expected_min:.4f}-{m.expected_max:.4f}] {status}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()