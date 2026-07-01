"""virome-qc-ext: Expected Range Reporting Extension for virome-qc."""

from .schema import Passport, ExpectedRange, ValidationReport, QualityTier
from .expected_ranges import (
    compute_expected_range,
    build_reference_profile,
    save_reference_profile,
    load_reference_profile,
)
from .validator import validate_sample, validate_from_file

__all__ = [
    "Passport",
    "ExpectedRange", 
    "ValidationReport",
    "QualityTier",
    "compute_expected_range",
    "build_reference_profile",
    "save_reference_profile",
    "load_reference_profile",
    "validate_sample",
    "validate_from_file",
]

__version__ = "0.1.0"