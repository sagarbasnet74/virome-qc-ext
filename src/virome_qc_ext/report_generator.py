"""Generate HTML and JSON validation reports."""

import json
from pathlib import Path

from .schema import ValidationReport, QualityTier


def generate_json_report(report: ValidationReport, output_path: Path) -> None:
    """Generate a JSON validation report."""
    with open(output_path, "w") as f:
        json.dump(report.model_dump(), f, indent=2)