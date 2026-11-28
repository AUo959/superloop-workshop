"""Multi-modal attention sensor fusion for PDP v2 MVP."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class AttentionState:
    attention_score: float
    attention_label: str
    confidence: float
    fused_features: Dict[str, float]


class AttentionSensorFusion:
    """Weighted fusion of breathing, typing, and movement-derived attention features."""

    def __init__(self):
        self.weights = {
            "breathing_coherence": 0.35,
            "typing_flow": 0.40,
            "movement_certainty": 0.25,
        }

    @staticmethod
    def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
        return max(low, min(high, value))

    def fuse(self, sensor_packet: Dict[str, float]) -> AttentionState:
        """Fuse heterogeneous signals into a robust attention estimate."""
        breathing = self._clamp(float(sensor_packet.get("breathing_coherence", 0.5)))
        typing_flow = self._clamp(float(sensor_packet.get("typing_flow", 0.5)))
        mouse_hesitation = self._clamp(float(sensor_packet.get("mouse_hesitation", 0.5)))
        movement_certainty = self._clamp(1.0 - mouse_hesitation)

        fused = {
            "breathing_coherence": breathing,
            "typing_flow": typing_flow,
            "movement_certainty": movement_certainty,
        }

        attention_score = (
            fused["breathing_coherence"] * self.weights["breathing_coherence"]
            + fused["typing_flow"] * self.weights["typing_flow"]
            + fused["movement_certainty"] * self.weights["movement_certainty"]
        )
        attention_score = self._clamp(attention_score)

        values = [fused["breathing_coherence"], fused["typing_flow"], fused["movement_certainty"]]
        mean_value = sum(values) / len(values)
        variance = sum((v - mean_value) ** 2 for v in values) / len(values)
        confidence = self._clamp(1.0 - (variance / 0.25))

        if attention_score >= 0.75:
            label = "focused"
        elif attention_score >= 0.55:
            label = "engaged"
        else:
            label = "distracted"

        return AttentionState(
            attention_score=attention_score,
            attention_label=label,
            confidence=confidence,
            fused_features=fused,
        )
