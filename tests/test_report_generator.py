"""Tests for report generation."""

import json
from pathlib import Path

from virome_qc_ext.schema import Passport, QualityTier
from virome_qc_ext.expected_ranges import build_reference_profile
from virome_qc_ext.validator import validate_sample
from virome_qc_ext.report_generator import generate_json_report


"""
def test_generate_html_report(tmp_path):
    fixtures = Path(__file__).parent / "fixtures"
    ranges = build_reference_profile(fixtures, "stool-vlp-tagmentation")
    
    with open(fixtures / "passport_stool_vlp_1.json") as f:
        passport = Passport(**json.load(f))
    
    report = validate_sample(passport, ranges)
    
    html_path = tmp_path / "report.html"
    assert html_path.exists()
    assert "virome-qc Validation Report" in html_path.read_text()
"""

def test_generate_json_report(tmp_path):
    fixtures = Path(__file__).parent / "fixtures"
    ranges = build_reference_profile(fixtures, "stool-vlp-tagmentation")
    
    with open(fixtures / "passport_stool_vlp_1.json") as f:
        passport = Passport(**json.load(f))
    
    report = validate_sample(passport, ranges)
    
    json_path = tmp_path / "report.json"
    generate_json_report(report, json_path)
    assert json_path.exists()
    
    data = json.loads(json_path.read_text())
    assert data["overall_status"] == "PASS"
