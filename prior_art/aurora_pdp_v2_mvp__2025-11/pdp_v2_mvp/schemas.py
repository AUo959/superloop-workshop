"""Typed DTOs for PDP v2 MVP API endpoints."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ThresholdCheck(BaseModel):
    metric: str
    observed: float
    target: float
    comparator: str
    passed: bool
    source: str = ""


class InitializeRequest(BaseModel):
    use_scipy: bool = Field(default=False)
    session_label: Optional[str] = Field(default=None)
    initial_state: Optional[Dict[str, float]] = Field(default=None)


class InitializeResponse(BaseModel):
    status: str
    session_id: str
    metrics: Dict[str, Any]
    thresholds_checked: List[ThresholdCheck]


class LiminalProcessRequest(BaseModel):
    session_id: str
    pressure: float = Field(default=100.0, ge=0.0)
    attention_focus: List[float] = Field(default_factory=lambda: [1.0, 1.0, 1.0, 1.0, 1.0])
    user_rhythm: float = Field(default=4.0, gt=0.0)
    message: str = Field(default="")


class LiminalProcessResponse(BaseModel):
    status: str
    session_id: str
    output_pressure: float
    metrics: Dict[str, Any]
    thresholds_checked: List[ThresholdCheck]


class ConsciousnessMetricsResponse(BaseModel):
    status: str
    session_id: str
    metrics: Dict[str, Any]
    thresholds_checked: List[ThresholdCheck]


class OptimizeParametersRequest(BaseModel):
    session_id: Optional[str] = Field(default=None)
    state: Dict[str, float] = Field(default_factory=dict)
    targets: Dict[str, float] = Field(default_factory=dict)


class OptimizeParametersResponse(BaseModel):
    status: str
    session_id: Optional[str]
    optimized_state: Dict[str, float]
    iterations: int
    converged: bool
    residual: float
    metrics: Dict[str, Any]
    thresholds_checked: List[ThresholdCheck]


class ErrorResponse(BaseModel):
    error_code: str
    message: str
    details: Dict[str, Any] = Field(default_factory=dict)
