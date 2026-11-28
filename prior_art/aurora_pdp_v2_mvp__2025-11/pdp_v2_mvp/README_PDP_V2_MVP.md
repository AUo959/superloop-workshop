# PDP v2 MVP

Standalone implementation of Productive Dialogue Protocol v2 MVP with:
- Runnable synthetic demo
- FastAPI endpoints
- Metric validation against committed targets
- Test suite (service + API + demo smoke)

## Layout

- `core/pneumatic_engine.py` - adapter over `biological_pneumatic_engine.py` with pure-Python fallback
- `services/` - optimizer, biofeedback tracker, attention fusion, validator, orchestration
- `api.py` - FastAPI router
- `main.py` - app factory
- `demo.py` - executable synthetic run
- `config/targets.yaml` - threshold constants and optimization targets
- `config/enhancement_status.yaml` - implementation/simulation/deferred matrix
- `tests/` - MVP tests

## Setup

From `Aurora_New_11_9/04_DEVELOPMENT/Python_Modules`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r pdp_v2_mvp/requirements.txt
```

## Run demo

```bash
python3 -m pdp_v2_mvp.demo
```

## Run API

```bash
uvicorn pdp_v2_mvp.main:app --reload --port 8012
```

## Run tests

```bash
pytest pdp_v2_mvp/tests -q
```

## Troubleshooting

- `ModuleNotFoundError: numpy` or `scipy`:
  - Install dependencies from `requirements.txt`.
  - Demo still runs in fallback mode if optional scientific imports are unavailable.
- `pytest: command not found`:
  - Activate your virtual environment and install `pytest`.
- FastAPI import failures:
  - Install `fastapi`, `pydantic`, and `uvicorn` in the active environment.
