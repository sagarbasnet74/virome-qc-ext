"""Tests for expected range computation."""

import json
from pathlib import Path

import pytest
from virome_qc_ext.schema import Passport
from virome_qc_ext.expected_ranges import (
    build_reference_profile,
    save_reference_profile,
    load_reference_profile,
    extract_metric,
)


def test_extract_metric_survival_rate():
    path = Path(__file__).parent / "fixtures" / "passport_stool_vlp_1.json"
    with open(path) as f:
        passport = Passport(**json.load(f))
    
    val = extract_metric(passport, "survival_rate")
    assert 0.7 < val < 1.0


def test_build_reference_profile():
    fixtures = Path(__file__).parent / "fixtures"
    ranges = build_reference_profile(fixtures, "stool-vlp-tagmentation")
    
    assert "survival_rate" in ranges
    assert "qc_survival_rate" in ranges
    assert ranges["survival_rate"].n_samples >= 5
    assert ranges["survival_rate"].min < ranges["survival_rate"].max


def test_save_and_load_reference_profile(tmp_path):
    fixtures = Path(__file__).parent / "fixtures"
    ranges = build_reference_profile(fixtures, "stool-vlp-tagmentation")
    
    out_path = tmp_path / "reference.json"
    save_reference_profile(ranges, out_path)
    assert out_path.exists()
    
    loaded = load_reference_profile(out_path)
    assert "survival_rate" in loaded
    assert loaded["survival_rate"].mean == ranges["survival_rate"].mean
