"""Compute expected ranges from a collection of virome-qc passports."""

import json
import statistics
from pathlib import Path
from typing import Dict, List, Optional

from .schema import Passport, ExpectedRange


def extract_metric(passport: Passport, metric: str) -> Optional[float]:
    """Extract a metric value from a passport by name."""
    metric_map = {
        "survival_rate": lambda p: p.survival_rate,
        "qc_survival_rate": lambda p: p.qc_survival_rate,
        "reads_input": lambda p: float(p.reads_input),
        "reads_passed": lambda p: float(p.reads_passed),
        "unique_reads": lambda p: float(p.unique_reads),
        "dedup_fraction": lambda p: p.contamination_summary.dedup_fraction if p.contamination_summary else None,
        "biological_contamination_fraction": lambda p: p.contamination_summary.biological_contamination_fraction if p.contamination_summary else None,
        "technical_artifacts_fraction": lambda p: p.contamination_summary.technical_artifacts_fraction if p.contamination_summary else None,
        "mean_gc": lambda p: p.ingestion.mean_gc if p.ingestion else None,
        "mean_quality": lambda p: p.ingestion.mean_quality if p.ingestion else None,
        "complexity_p2": lambda p: p.ingestion.complexity_p2 if p.ingestion else None,
        "adapter_3prime_rate": lambda p: p.ingestion.adapter_3prime_rate if p.ingestion else None,
        "adapter_internal_rate": lambda p: p.ingestion.adapter_internal_rate if p.ingestion else None,
    }
    
    if metric not in metric_map:
        return None
    
    return metric_map[metric](passport)


def compute_expected_range(
    passports: List[Passport],
    metric: str,
    profile: str,
    outlier_z: float = 2.0,
    min_samples: int = 3
) -> Optional[ExpectedRange]:
    """Compute mean +/- z*std expected range from a list of passports."""
    
    values = []
    for p in passports:
        if p.profile != profile:
            continue
        val = extract_metric(p, metric)
        if val is not None:
            values.append(val)
    
    if len(values) < min_samples:
        return None
    
    mean = statistics.mean(values)
    std = statistics.stdev(values) if len(values) > 1 else 0.0
    
    raw_min = mean - outlier_z * std
    raw_max = mean + outlier_z * std
    
    is_fraction = metric in {
        "survival_rate", "qc_survival_rate", "dedup_fraction",
        "biological_contamination_fraction", "technical_artifacts_fraction",
        "mean_gc", "adapter_3prime_rate", "adapter_internal_rate"
    }
    
    if is_fraction:
        min_val = max(0.0, raw_min)
        max_val = min(1.0, raw_max)
    else:
        min_val = raw_min
        max_val = raw_max
    
    return ExpectedRange(
        metric=metric,
        profile=profile,
        mean=round(mean, 6),
        std=round(std, 6),
        min=round(min_val, 6),
        max=round(max_val, 6),
        n_samples=len(values)
    )


def build_reference_profile(
    passport_dir: Path,
    profile: str,
    metrics: Optional[List[str]] = None,
    outlier_z: float = 2.0
) -> Dict[str, ExpectedRange]:
    """Build expected ranges for all metrics from a directory of passport JSONs."""
    
    if metrics is None:
        metrics = [
            "survival_rate",
            "qc_survival_rate",
            "dedup_fraction",
            "biological_contamination_fraction",
            "technical_artifacts_fraction",
            "mean_gc",
            "mean_quality",
            "complexity_p2",
            "adapter_3prime_rate",
            "adapter_internal_rate",
        ]
    
    passports = []
    for path in passport_dir.glob("*.json"):
        with open(path) as f:
            data = json.load(f)
            passports.append(Passport(**data))
    
    ranges = {}
    for metric in metrics:
        rng = compute_expected_range(passports, metric, profile, outlier_z)
        if rng:
            ranges[metric] = rng
    
    return ranges


def save_reference_profile(
    ranges: Dict[str, ExpectedRange],
    output_path: Path
) -> None:
    """Save reference ranges to JSON."""
    data = {k: v.model_dump() for k, v in ranges.items()}
    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)


def load_reference_profile(path: Path) -> Dict[str, ExpectedRange]:
    """Load reference ranges from JSON."""
    with open(path) as f:
        data = json.load(f)
    return {k: ExpectedRange(**v) for k, v in data.items()}