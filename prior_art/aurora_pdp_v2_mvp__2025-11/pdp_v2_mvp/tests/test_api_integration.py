import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from pdp_v2_mvp.main import create_app


def test_api_end_to_end_session_flow():
    client = TestClient(create_app())

    init = client.post("/pdp/v2/initialize", json={})
    assert init.status_code == 200
    init_payload = init.json()
    session_id = init_payload["session_id"]

    process = client.post(
        "/pdp/v2/process-liminal",
        json={
            "session_id": session_id,
            "pressure": 96.0,
            "attention_focus": [1.0, 1.0, 0.95, 1.1, 0.9],
            "user_rhythm": 4.1,
            "message": "integration test",
        },
    )
    assert process.status_code == 200
    process_payload = process.json()
    assert process_payload["session_id"] == session_id

    optimize = client.post(
        "/pdp/v2/optimize-parameters",
        json={
            "session_id": session_id,
            "state": {"viscosity": 0.18, "breathing_frequency": 0.17, "rhythm_perception": 0.7},
            "targets": {"viscosity": 0.1, "breathing_frequency": 0.25, "rhythm_perception": 0.8},
        },
    )
    assert optimize.status_code == 200
    optimize_payload = optimize.json()
    assert "optimized_state" in optimize_payload
    assert isinstance(optimize_payload["thresholds_checked"], list)
