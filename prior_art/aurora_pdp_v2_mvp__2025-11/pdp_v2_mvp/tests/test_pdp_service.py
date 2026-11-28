import asyncio

from pdp_v2_mvp.services.pdp_service import PDPV2Service


def test_initialize_returns_session_and_baseline():
    service = PDPV2Service(use_scipy=False)
    result = asyncio.run(service.initialize(use_scipy=False))

    assert result["status"] == "initialized"
    assert result["session_id"].startswith("pdpv2-")

    coefficient = result["metrics"]["quantum_entanglement_coefficient"]
    assert 0.85 <= coefficient <= 1.0
    assert result["metrics"]["baseline_unified_state"] >= 0.0
    assert result["thresholds_checked"]


def test_process_liminal_returns_latency_efficiency_quality():
    service = PDPV2Service(use_scipy=False)
    init = asyncio.run(service.initialize(use_scipy=False))

    result = asyncio.run(
        service.process_liminal(
            session_id=init["session_id"],
            pressure=95.0,
            attention_focus=[1.0, 0.9, 1.1, 1.0, 0.95],
            user_rhythm=4.2,
            message="validation",
        )
    )

    assert result["session_id"] == init["session_id"]
    assert result["output_pressure"] >= 0.0

    metrics = result["metrics"]
    assert metrics["response_latency_ms"] >= 0.0
    assert metrics["processing_efficiency"] >= 0.0
    assert metrics["quality"] >= 0.0
    assert metrics["entrainment_strength"] >= 0.0
    assert isinstance(result["thresholds_checked"], list)
