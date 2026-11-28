# Prior art: PDP v2 MVP and biological pneumatic engine (2025-11)

**Status:** archived prior art. **Evidence class:** none. It has not been reviewed, it is not part of any experiment, and nothing in `src/` imports it.

## What this is

This is a Python implementation of the biological pneumatic engine and a "PDP v2 MVP" service built around it. It was written in November 2025 in the owner's earlier Aurora workspace (`projects/Aurora_New_11_9/04_DEVELOPMENT/Python_Modules/`). Until now it existed only on the owner's local disk.

- `biological_pneumatic_engine.py` implements pressure-differential information flow, breathing-phase coupling and rhythm entrainment. These are the mechanisms described in [the pneumatic computation whitepaper](../../docs/whitepapers/PNEUMATIC_COMPUTATION__WHITEPAPER__BIOLOGICAL_PNEUMATIC_ENGINE__v0.1__2026-07-10.md).
- `pdp_v2_mvp/` contains an adapter over that engine with a pure-Python fallback. It also has optimizer, attention-fusion, biofeedback and metrics-validator services, a FastAPI router, a synthetic demo and a pytest suite. Its own setup notes are in [pdp_v2_mvp/README_PDP_V2_MVP.md](pdp_v2_mvp/README_PDP_V2_MVP.md).

## Why it is here

The whitepaper is in this repository, but the only implementation it was derived from was not. This directory preserves that implementation as a reference, so that later formalization work can cite it, compare against it or falsify it.

## Independence and provenance

The files are byte-identical to the local originals. Hashes are in [MANIFEST_SHA256.txt](MANIFEST_SHA256.txt), and `__pycache__` was dropped. The code contains no Aurora imports.

Its docstrings and comments use Aurora terms ("Aurora PDP", "consciousness gradient"). Under [CONTRIBUTING.md](../../CONTRIBUTING.md) ("Architectural independence"), none of those names or concepts are adopted by Superloop Workshop by being archived here. Any mechanism taken from this code must be re-derived, formalized and tested through the normal experiment path.

Its claims are not inherited either. The cited literature, the "consciousness" framing and the configured targets in `config/targets.yaml` are unverified assertions of the original author.

## Running it (optional)

The suite runs from this directory. It is not part of the repository's CI, which only discovers `tests/`.

```bash
pip install -r pdp_v2_mvp/requirements.txt
python -m pytest pdp_v2_mvp/tests -q
```

On 2026-11-28, with numpy and pytest installed and without fastapi, the result was 6 passed and 1 skipped (the API test needs fastapi).
