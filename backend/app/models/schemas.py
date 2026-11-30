"""Pydantic models for HTML video compositions, timeline clips, diagnostics, and overrides."""

from __future__ import annotations
from datetime import datetime, timezone

from typing import Any, Literal, Optional
from pydantic import BaseModel, Field, field_validator


class ClipModel(BaseModel):
    id: str
    composition_id: str
    element_id: str
    tag_name: str
    track_index: int
    start_sec: float
    duration_sec: float
    label: str
    x_offset: float = 0.0
    y_offset: float = 0.0
    scale: float = 1.0
    opacity: float = 1.0
    color_grading: str = ""
    src_path: str = ""
    updated_at: str


class DiagnosticIssue(BaseModel):
    code: str
    severity: Literal["error", "warning", "info"]
    element_id: str | None = None
    message: str
    remediation: str


class ConcurrencyWindow(BaseModel):
    start_frame: int
    end_frame: int
    active_video_count: int
    active_clip_ids: list[str]
    docker_stall_risk: bool


class CompositionDiagnostics(BaseModel):
    composition_id: str
    readiness_score: int
    status: Literal["ready", "warning", "blocked"]
    entry_path_mismatch: bool
    has_gsap_timeline: bool
    max_concurrent_videos: int
    peak_concurrency_windows: list[ConcurrencyWindow]
    issues: list[DiagnosticIssue]


class CompositionCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=160)
    entry_path: str = Field(default="index.html", min_length=1, max_length=240)
    scaffold_root_path: str = Field(default="index.html", min_length=1, max_length=240)
    html_source: str = Field(..., min_length=16)
    composition_attr_id: str = Field(default="composition", min_length=1, max_length=120)
    width: int = Field(default=1920, ge=1, le=7680)
    height: int = Field(default=1080, ge=1, le=4320)
    fps: int = Field(default=30, ge=1, le=120)
    duration_sec: float = Field(default=10.0, gt=0.0, le=3600.0)
    total_frames: int = Field(default=300, ge=1, le=432000)
    readiness_score: int = Field(default=0, ge=0, le=100)

    @field_validator("title", "entry_path", "scaffold_root_path", "composition_attr_id")
    @classmethod
    def strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be blank")
        return cleaned


class CompositionImportRequest(BaseModel):
    file_path: str = Field(..., description="Path to the HTML file to import")

    title: Optional[str] = None
    entry_path: Optional[str] = None
    scaffold_root_path: Optional[str] = None
    composition_attr_id: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    fps: Optional[int] = None
    duration_sec: Optional[float] = None
    total_frames: Optional[int] = None
    readiness_score: Optional[int] = None

    @field_validator("file_path")
    @classmethod
    def validate_file_path(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("file_path must not be blank")
        return cleaned

class ClipOverrideRequest(BaseModel):
    label: str | None = Field(default=None, min_length=1, max_length=200)
    start_sec: float | None = Field(default=None, ge=0.0, le=3600.0)
    duration_sec: float | None = Field(default=None, gt=0.0, le=3600.0)
    track_index: int | None = Field(default=None, ge=0, le=64)
    x_offset: float | None = Field(default=None, ge=-10000.0, le=10000.0)
    y_offset: float | None = Field(default=None, ge=-10000.0, le=10000.0)
    scale: float | None = Field(default=None, gt=0.05, le=20.0)
    opacity: float | None = Field(default=None, ge=0.0, le=1.0)


class ClipOverrideResponse(BaseModel):
    clip: ClipModel
    applied_fields: list[str]


class AuditEventModel(BaseModel):
    id: int
    composition_id: str
    action: str
    actor: str
    summary: str
    details_json: str
    created_at: str


class CompositionSummary(BaseModel):
    id: str
    title: str
    entry_path: str
    scaffold_root_path: str
    composition_attr_id: str
    width: int
    height: int
    fps: int
    duration_sec: float
    total_frames: int
    readiness_score: int
    status: Literal["ready", "warning", "blocked"]
    clip_count: int
    created_at: str
    updated_at: str


class CompositionDetail(CompositionSummary):
    html_source: str
    clips: list[ClipModel]
    diagnostics: CompositionDiagnostics
    audit_events: list[AuditEventModel]


class PaginatedCompositions(BaseModel):
    items: list[CompositionSummary]
    total: int
    limit: int
    offset: int

class BenchmarkSceneModel(BaseModel):
    """A deterministic benchmark scene with labeled timeline, layout, and capture hazards."""
    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str = Field(..., min_length=1, max_length=200)
    html_source: str
    fps: int = 30
    total_frames: int
    layout_markers: dict = Field(default_factory=dict)
    timeline_events: list[dict] = Field(default_factory=list)
    capture_hazards: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class BenchmarkEvaluationRequest(BaseModel):
    """Request to evaluate scene repair against benchmark."""
    scene_id: str
    repaired_html: str
    repair_description: str | None = Field(default=None, max_length=500)


class BenchmarkEvaluationResult(BaseModel):
    """Result of benchmark evaluation with precision, recall, frame-time compliance."""
    scene_id: str
    precision: float = Field(ge=0.0, le=1.0)
    recall: float = Field(ge=0.0, le=1.0)
    frame_time_compliance: float = Field(ge=0.0, le=1.0)
    hazards_detected: int
    hazards_recovered: int
    repaired_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class PaginatedBenchmarkEvaluations(BaseModel):
    items: list[BenchmarkEvaluationResult]
    total: int
    limit: int
    offset: int
