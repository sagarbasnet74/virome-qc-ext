"""Pydantic models for virome-qc passport and expected range reporting."""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Tuple
from enum import Enum


class QualityTier(str, Enum):
    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"


class QcFlag(BaseModel):
    code: str
    message: str
    severity: QualityTier


class ContaminationSummary(BaseModel):
    biological_contamination_removed: int
    biological_contamination_fraction: float
    technical_artifacts_removed: int
    technical_artifacts_fraction: float
    total_removed: int
    total_removed_fraction: float
    dedup_removed: int
    dedup_fraction: float
    unique_reads: int
    qc_survival_rate: float


class IngestionData(BaseModel):
    reads_scanned: Optional[int] = None
    platform: Optional[Dict] = None
    read_length: Optional[int] = None
    paired: Optional[bool] = None
    mean_quality: Optional[float] = None
    mean_gc: Optional[float] = None
    n_rate: Optional[float] = None
    complexity_p2: Optional[float] = None
    quality_binned: Optional[bool] = None
    dominant_adapter: Optional[str] = None
    adapter_3prime_rate: Optional[float] = None
    adapter_internal_rate: Optional[float] = None
    r2_quality_delta: Optional[float] = None


class ModuleReport(BaseModel):
    name: str
    reads_processed: int = 0
    reads_removed: int = 0
    reads_modified: int = 0
    bases_removed: int = 0
    extra: Dict = Field(default_factory=dict)


class Passport(BaseModel):
    """Full virome-qc passport schema."""
    tool_version: str
    profile: str
    reads_input: int
    reads_passed: int
    survival_rate: float
    unique_reads: int = 0
    qc_survival_rate: float = 0.0
    pairs_passed: int = 0
    singletons: int = 0
    pairs_merged: int = 0
    modules: List[ModuleReport] = Field(default_factory=list)
    flags: List[QcFlag] = Field(default_factory=list)
    quality_tier: QualityTier = QualityTier.PASS
    qa_stats: Optional[Dict] = None
    provenance: Optional[Dict] = None
    ingestion: Optional[IngestionData] = None
    parameters: Optional[Dict] = None
    erv_analysis: Optional[Dict] = None
    contamination_summary: Optional[ContaminationSummary] = None


class ExpectedRange(BaseModel):
    """Computed expected range for a single metric."""
    metric: str
    profile: str
    mean: float
    std: float
    min: float
    max: float
    n_samples: int
    unit: Optional[str] = None


class MetricValidation(BaseModel):
    """Result of validating one metric against its expected range."""
    metric: str
    value: float
    expected_min: float
    expected_max: float
    status: QualityTier
    deviation: Optional[float] = None


class ValidationReport(BaseModel):
    """Full validation report for a sample."""
    sample_id: str
    profile: str
    metrics_validated: List[MetricValidation]
    overall_status: QualityTier
    flags: List[str] = Field(default_factory=list)
