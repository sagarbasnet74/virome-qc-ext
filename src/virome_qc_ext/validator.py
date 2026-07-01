"""Validate a sample passport against expected reference ranges."""

from pathlib import Path
from typing import Dict, List, Optional

from .schema import (
    Passport, ExpectedRange, MetricValidation, 
    ValidationReport, QualityTier
)
from .expected_ranges import load_reference_profile, extract_metric


def validate_sample(
    passport: Passport,
    reference_ranges: Dict[str, ExpectedRange],
    strict_mode: bool = False
) -> ValidationReport:
    """Validate a sample's metrics against expected ranges."""
    
    metrics_validated = []
    flags = []
    has_fail = False
    has_warn = False
    
    for metric, expected in reference_ranges.items():
        value = extract_metric(passport, metric)
        
        if value is None:
            flags.append(f"Missing metric: {metric}")
            continue
        
        # Determine status
        if value < expected.min or value > expected.max:
            # Calculate how many std devs outside
            if expected.std > 0:
                deviation = abs(value - expected.mean) / expected.std
            else:
                deviation = 0.0
            
            if strict_mode or deviation > 3.0:
                status = QualityTier.FAIL
                has_fail = True
            else:
                status = QualityTier.WARN
                has_warn = True
        else:
            status = QualityTier.PASS
            deviation = None
        
        metrics_validated.append(MetricValidation(
            metric=metric,
            value=round(value, 6),
            expected_min=expected.min,
            expected_max=expected.max,
            status=status,
            deviation=round(deviation, 2) if deviation else None
        ))
    
    overall = QualityTier.PASS
    if has_fail:
        overall = QualityTier.FAIL
    elif has_warn:
        overall = QualityTier.WARN
    
    return ValidationReport(
        sample_id=f"{passport.profile}_{passport.reads_input}",
        profile=passport.profile,
        metrics_validated=metrics_validated,
        overall_status=overall,
        flags=flags
    )


def validate_from_file(
    passport_path: Path,
    reference_path: Path,
    strict_mode: bool = False
) -> ValidationReport:
    """Validate a passport file against a reference profile file."""
    import json
    
    with open(passport_path) as f:
        passport = Passport(**json.load(f))
    
    reference = load_reference_profile(reference_path)
    return validate_sample(passport, reference, strict_mode)
