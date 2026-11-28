"""Runnable PDP v2 MVP demo."""

from __future__ import annotations

import asyncio
from typing import Dict

from .services.pdp_service import PDPV2Service


def _print_thresholds(thresholds):
    for item in thresholds:
        status = "PASS" if item.get("passed") else "FAIL"
        print(
            f"  - [{status}] {item.get('metric')}: "
            f"{item.get('observed'):.4f} {item.get('comparator')} {item.get('target'):.4f}"
        )


async def run_demo() -> Dict[str, object]:
    service = PDPV2Service(use_scipy=False)

    print("PDP v2 MVP Demo")
    print("=" * 60)

    initialize = await service.initialize(use_scipy=False)
    session_id = initialize["session_id"]

    print(f"Session: {session_id}")
    print(f"Engine Mode: {initialize['metrics']['engine_mode']}")

    turns = [
        {"pressure": 100.0, "attention_focus": [1.0, 1.0, 0.9, 1.1, 1.0], "user_rhythm": 4.2, "message": "complex query"},
        {"pressure": 92.0, "attention_focus": [1.0, 0.9, 1.0, 1.0, 0.95], "user_rhythm": 4.4, "message": "follow up"},
        {"pressure": 88.0, "attention_focus": [1.1, 1.0, 1.0, 0.9, 0.9], "user_rhythm": 4.3, "message": "clarify"},
    ]

    last_result = None
    for idx, turn in enumerate(turns, start=1):
        result = await service.process_liminal(session_id=session_id, **turn)
        last_result = result
        print(f"\nTurn {idx}:")
        print(f"  Latency: {result['metrics']['response_latency_ms']:.2f} ms")
        print(f"  Efficiency: {result['metrics']['processing_efficiency']:.3f}")
        print(f"  Entrainment: {result['metrics']['entrainment_strength']:.3f}")
        print(f"  Cognitive Boost: {result['metrics']['cognitive_boost_percent']:.2f}%")

    optimize = await service.optimize_parameters(
        session_id=session_id,
        state={"viscosity": 0.20, "breathing_frequency": 0.18, "rhythm_perception": 0.72},
        targets={"viscosity": 0.10, "breathing_frequency": 0.25, "rhythm_perception": 0.80},
    )

    print("\nMetric Compliance")
    print("-" * 60)
    if last_result is not None:
        _print_thresholds(last_result["thresholds_checked"])

    print("\nOptimization")
    print("-" * 60)
    print(f"  Status: {optimize['status']}")
    print(f"  Iterations: {optimize['iterations']}")
    print(f"  Residual: {optimize['residual']:.6f}")

    print("\nEnhancement Status")
    print("-" * 60)
    for item in service.get_enhancement_status():
        print(f"  - {item['enhancement']}: {item['status']}")

    return {
        "initialize": initialize,
        "last_result": last_result,
        "optimize": optimize,
    }


def main() -> None:
    asyncio.run(run_demo())


if __name__ == "__main__":
    main()
