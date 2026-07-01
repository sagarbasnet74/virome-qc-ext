"""Tests for sample validation."""

import json
from pathlib import Path

import pytest
from virome_qc_ext.schema import Passport, QualityTier
from virome_qc_ext.expected_ranges import build_reference_profile
from virome_qc_ext.validator import validate_sample


def test_normal_sample_passes():
    fixtures = Path(__file__).parent / "fixtures"
    ranges = build_reference_profile(fixtures, "stool-vlp-tagmentation")
    
    # Load a normal passport
    with open(fixtures / "passport_stool_vlp_1.json") as f:
        passport = Passport(**json.load(f))
    
    report = validate_sample(passport, ranges)
    assert report.overall_status == QualityTier.PASS


def test_outlier_sample_fails():
    fixtures = Path(__file__).parent / "fixtures"
    ranges = build_reference_profile(fixtures, "stool-vlp-tagmentation")
    
    with open(fixtures / "passport_stool_vlp_outlier.json") as f:
        passport = Passport(**json.load(f))
    
    report = validate_sample(passport, ranges)
    # Should at least WARN, if not FAIL
    assert report.overall_status in (QualityTier.WARN, QualityTier.FAIL)
    assert any(m.status in (QualityTier.WARN, QualityTier.FAIL) for m in report.metrics_validated)
