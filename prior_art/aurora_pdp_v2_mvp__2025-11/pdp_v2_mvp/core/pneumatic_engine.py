"""Adapter around the existing biological pneumatic engine with a pure-Python fallback."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class _FallbackState:
    breathing_phase: float = 0.0
    rhythm_perception: float = 0.75
    user_rhythm_history: List[float] = field(default_factory=list)
    ai_rhythm_history: List[float] = field(default_factory=list)
    latency_history: List[float] = field(default_factory=list)
    efficiency_history: List[float] = field(default_factory=list)
    entrainment_history: List[float] = field(default_factory=list)
    quality_history: List[float] = field(default_factory=list)


class _FallbackPneumaticEngine:
    """Pure Python fallback that mirrors the core behavior of the reference engine."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        cfg = config or {}
        self.viscosity = float(cfg.get("viscosity", 0.1))
        self.breathing_frequency = float(cfg.get("breathing_frequency", 0.25))
        rhythm_perception = float(cfg.get("rhythm_perception", 0.75))
        self.state = _FallbackState(rhythm_perception=rhythm_perception)

    def _update_entrainment(self, user_rhythm: float, ai_rhythm: float) -> float:
        self.state.user_rhythm_history.append(user_rhythm)
        self.state.ai_rhythm_history.append(ai_rhythm)

        if len(self.state.user_rhythm_history) > 10:
            self.state.user_rhythm_history.pop(0)
            self.state.ai_rhythm_history.pop(0)

        if len(self.state.user_rhythm_history) < 3:
            return 0.0

        diffs = [
            abs(u - a)
            for u, a in zip(self.state.user_rhythm_history, self.state.ai_rhythm_history)
        ]
        avg_diff = sum(diffs) / len(diffs)
        similarity = 1.0 - min(avg_diff / 5.0, 1.0)
        return max(0.0, min(1.0, similarity * self.state.rhythm_perception))

    async def process_dialogue_turn(self, input_data: Dict[str, Any]) -> Dict[str, float]:
        pressure = float(input_data.get("pressure", 100.0))
        attention = input_data.get("attention_focus", [1.0, 1.0, 1.0, 1.0, 1.0])
        user_rhythm = float(input_data.get("user_rhythm", 4.0))

        if not attention:
            attention = [1.0]

        self.state.breathing_phase = (
            self.state.breathing_phase + 2.0 * math.pi * self.breathing_frequency * 0.1
        ) % (2.0 * math.pi)

        attention_pairs = max(len(attention) - 1, 1)
        pressure_gradient = sum(
            abs(float(attention[i]) - float(attention[i + 1]))
            for i in range(len(attention) - 1)
        ) / attention_pairs

        base_latency_ms = 5.0
        viscosity_penalty = self.viscosity * 2.0
        pressure_penalty = abs(pressure - 90.0) / 40.0
        gradient_penalty = pressure_gradient * 3.0
        breathing_benefit = 0.5 * math.cos(self.state.breathing_phase)

        latency_ms = max(
            2.0,
            base_latency_ms
            + viscosity_penalty
            + pressure_penalty
            + gradient_penalty
            - breathing_benefit,
        )
        efficiency = max(0.0, min(1.0, 1.0 - (latency_ms / 50.0)))

        ai_rhythm = 5.0
        entrainment = self._update_entrainment(user_rhythm=user_rhythm, ai_rhythm=ai_rhythm)
        convergence_rate = 0.3 * entrainment
        optimal_ai_rhythm = (ai_rhythm * (1.0 - convergence_rate)) + (user_rhythm * convergence_rate)

        quality = min(1.0, 0.5 + (entrainment * 0.4) + (self.state.rhythm_perception * 0.1))
        cognitive_state = 0.7 + 0.15 * math.sin(self.state.breathing_phase)
        output_pressure = max(0.0, pressure * (0.6 + (0.25 * efficiency)))

        self.state.latency_history.append(latency_ms)
        self.state.efficiency_history.append(efficiency)
        self.state.entrainment_history.append(entrainment)
        self.state.quality_history.append(quality)

        return {
            "response": output_pressure,
            "latency_ms": latency_ms,
            "efficiency": efficiency,
            "quality": quality,
            "entrainment": entrainment,
            "optimal_ai_rhythm": optimal_ai_rhythm,
            "cognitive_state": cognitive_state,
            "breathing_phase": self.state.breathing_phase,
        }

    def get_performance_summary(self) -> Dict[str, float]:
        def _mean(values: List[float]) -> float:
            return sum(values) / len(values) if values else 0.0

        return {
            "mean_latency_ms": _mean(self.state.latency_history),
            "mean_efficiency": _mean(self.state.efficiency_history),
            "mean_entrainment": _mean(self.state.entrainment_history),
            "mean_quality": _mean(self.state.quality_history),
            "total_turns": float(len(self.state.latency_history)),
        }


class PneumaticEngineAdapter:
    """
    Adapter that prefers the canonical `biological_pneumatic_engine.py` module.
    Falls back to an internal deterministic model if optional scientific deps are absent.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None, use_scipy: bool = False):
        self.config = config or {}
        self.mode = "fallback"
        self._engine: Any = _FallbackPneumaticEngine(self.config)

        if use_scipy:
            # Use the external engine only if its dependencies are available.
            # Only missing-dependency errors degrade to fallback; real defects
            # in the external engine must surface, not silently disappear.
            try:
                from biological_pneumatic_engine import BiologicalPneumaticEngine  # type: ignore

                self._engine = BiologicalPneumaticEngine(self.config)
                self.mode = "external"
            except ImportError:
                self.mode = "fallback"

    async def process_turn(self, input_data: Dict[str, Any]) -> Dict[str, float]:
        result = await self._engine.process_dialogue_turn(input_data)
        return {
            "output_pressure": float(result.get("response", 0.0)),
            "response_latency_ms": float(result.get("latency_ms", 0.0)),
            "processing_efficiency": float(result.get("efficiency", 0.0)),
            "quality": float(result.get("quality", 0.0)),
            "entrainment_strength": float(result.get("entrainment", 0.0)),
            "optimal_ai_rhythm": float(result.get("optimal_ai_rhythm", 0.0)),
            "cognitive_state": float(result.get("cognitive_state", 0.0)),
            "breathing_phase": float(result.get("breathing_phase", 0.0)),
            "engine_mode": self.mode,
        }

    def get_performance_summary(self) -> Dict[str, float]:
        return self._engine.get_performance_summary()
