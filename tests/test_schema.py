"""Tests for schema models."""

import pytest
from virome_qc_ext.schema import Passport, ExpectedRange, QualityTier


def test_passport_loads_from_mock():
    import json
    from pathlib import Path
    
    path = Path(__file__).parent / "fixtures" / "passport_stool_vlp_1.json"
    with open(path) as f:
        data = json.load(f)
    
    passport = Passport(**data)
    assert passport.profile == "stool-vlp-tagmentation"
    assert passport.quality_tier == QualityTier.PASS
    assert passport.reads_input > 0
    assert passport.survival_rate > 0


def test_expected_range_creation():
    rng = ExpectedRange(
        metric="survival_rate",
        profile="stool-vlp-tagmentation",
        mean=0.85,
        std=0.03,
        min=0.79,
        max=0.91,
        n_samples=5
    )
    assert rng.metric == "survival_rate"
    assert rng.min < rng.mean < rng.max
