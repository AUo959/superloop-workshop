"""Biofeedback consciousness tracker for PDP v2 MVP."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class ConsciousnessState:
    unified_state: float
    metrics: Dict[str, float]


class BiofeedbackConsciousnessTracker:
    """Synthetic multimodal consciousness measurement with baseline calibration."""

    def __init__(self):
        self.baseline: Optional[Dict[str, float]] = None

    @staticmethod
    def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
        return max(low, min(high, value))

    def calibrate_baseline(self, duration_minutes: int = 5) -> Dict[str, float]:
        """Establish baseline values used for relative consciousness scoring."""
        self.baseline = {
            "duration_minutes": float(duration_minutes),
            "breathing_hz": 0.25,
            "hrv_rmssd": 42.0,
            "skin_conductance_us": 6.0,
            "typing_interval_ms": 190.0,
            "mouse_hesitation": 0.22,
        }
        return dict(self.baseline)

    def measure(self, snapshot: Dict[str, float]) -> ConsciousnessState:
        """Measure consciousness state from a sensor snapshot."""
        if self.baseline is None:
            self.calibrate_baseline()

        assert self.baseline is not None

        breathing_hz = float(snapshot.get("breathing_hz", self.baseline["breathing_hz"]))
        hrv_rmssd = float(snapshot.get("hrv_rmssd", self.baseline["hrv_rmssd"]))
        skin_conductance = float(
            snapshot.get("skin_conductance_us", self.baseline["skin_conductance_us"])
        )
        typing_interval = float(
            snapshot.get("typing_interval_ms", self.baseline["typing_interval_ms"])
        )
        mouse_hesitation = float(
            snapshot.get("mouse_hesitation", self.baseline["mouse_hesitation"])
        )

        if breathing_hz <= 0.0:
            raise ValueError("breathing_hz must be positive")
        if hrv_rmssd <= 0.0:
            raise ValueError("hrv_rmssd must be positive")
        if skin_conductance < 0.0:
            raise ValueError("skin_conductance_us must be non-negative")
        if typing_interval <= 0.0:
            raise ValueError("typing_interval_ms must be positive")
        if mouse_hesitation < 0.0 or mouse_hesitation > 1.0:
            raise ValueError("mouse_hesitation must be within [0, 1]")

        breathing_coherence = self._clamp(
            1.0 - abs(breathing_hz - self.baseline["breathing_hz"]) / 0.2
        )
        autonomic_balance = self._clamp(
            1.0 - abs(hrv_rmssd - self.baseline["hrv_rmssd"]) / self.baseline["hrv_rmssd"]
        )
        arousal_level = self._clamp(
            1.0 - abs(skin_conductance - self.baseline["skin_conductance_us"]) / 12.0
        )
        typing_flow = self._clamp(1.0 - abs(typing_interval - self.baseline["typing_interval_ms"]) / 220.0)
        decision_confidence = self._clamp(1.0 - mouse_hesitation)

        metrics = {
            "breathing_coherence": breathing_coherence,
            "autonomic_balance": autonomic_balance,
            "arousal_level": arousal_level,
            "typing_flow": typing_flow,
            "decision_confidence": decision_confidence,
        }

        unified_state = (
            0.25 * breathing_coherence
            + 0.20 * autonomic_balance
            + 0.15 * arousal_level
            + 0.20 * typing_flow
            + 0.20 * decision_confidence
        )
        unified_state = self._clamp(unified_state)

        return ConsciousnessState(unified_state=unified_state, metrics=metrics)
