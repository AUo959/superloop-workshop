"""FastAPI router exposing PDP v2 MVP endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from .schemas import (
    ConsciousnessMetricsResponse,
    InitializeRequest,
    InitializeResponse,
    LiminalProcessRequest,
    LiminalProcessResponse,
    OptimizeParametersRequest,
    OptimizeParametersResponse,
)
from .services.pdp_service import PDPV2Service

router = APIRouter(prefix="/pdp/v2", tags=["pdp-v2-mvp"])
service = PDPV2Service()


def _structured_http_error(status_code: int, code: str, message: str, details: dict) -> HTTPException:
    return HTTPException(
        status_code=status_code,
        detail={
            "error_code": code,
            "message": message,
            "details": details,
        },
    )


@router.post("/initialize", response_model=InitializeResponse)
async def initialize_pdp_session(request: InitializeRequest) -> InitializeResponse:
    try:
        result = await service.initialize(
            use_scipy=request.use_scipy,
            initial_state=request.initial_state,
        )
        return InitializeResponse(**result)
    except ValueError as exc:
        raise _structured_http_error(422, "invalid_input", str(exc), {})


@router.post("/process-liminal", response_model=LiminalProcessResponse)
async def process_liminal_information(request: LiminalProcessRequest) -> LiminalProcessResponse:
    try:
        result = await service.process_liminal(
            session_id=request.session_id,
            pressure=request.pressure,
            attention_focus=request.attention_focus,
            user_rhythm=request.user_rhythm,
            message=request.message,
        )
        return LiminalProcessResponse(**result)
    except KeyError as exc:
        raise _structured_http_error(404, "session_not_found", str(exc), {"session_id": request.session_id})
    except ValueError as exc:
        raise _structured_http_error(422, "invalid_input", str(exc), {"session_id": request.session_id})


@router.get("/consciousness-metrics", response_model=ConsciousnessMetricsResponse)
async def get_consciousness_metrics(session_id: str = Query(...)) -> ConsciousnessMetricsResponse:
    try:
        result = await service.get_consciousness_metrics(session_id=session_id)
        return ConsciousnessMetricsResponse(**result)
    except KeyError as exc:
        raise _structured_http_error(404, "session_not_found", str(exc), {"session_id": session_id})


@router.post("/optimize-parameters", response_model=OptimizeParametersResponse)
async def optimize_parameters(request: OptimizeParametersRequest) -> OptimizeParametersResponse:
    try:
        result = await service.optimize_parameters(
            session_id=request.session_id,
            state=request.state,
            targets=request.targets,
        )
        return OptimizeParametersResponse(**result)
    except ValueError as exc:
        raise _structured_http_error(422, "invalid_input", str(exc), {})


@router.get("/biofeedback-calibration", response_model=ConsciousnessMetricsResponse)
async def biofeedback_calibration(
    session_id: str = Query(...),
    duration_minutes: int = Query(default=5, ge=1, le=30),
) -> ConsciousnessMetricsResponse:
    try:
        result = await service.recalibrate_biofeedback(
            session_id=session_id,
            duration_minutes=duration_minutes,
        )
        return ConsciousnessMetricsResponse(**result)
    except KeyError as exc:
        raise _structured_http_error(404, "session_not_found", str(exc), {"session_id": session_id})
    except ValueError as exc:
        raise _structured_http_error(422, "invalid_input", str(exc), {"session_id": session_id})
