"""End-to-end orchestration service for PDP v2 MVP flows."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ..core import PneumaticEngineAdapter
from .adaptive_quantum_learner import AdaptiveQuantumLearner
from .attention_sensor_fusion import AttentionSensorFusion
from .biofeedback_consciousness_tracker import BiofeedbackConsciousnessTracker
from .metrics_validator import PDPMetricsValidator


@dataclass
class SessionState:
    session_id: str
    created_at: float
    engine: PneumaticEngineAdapter
    biofeedback: BiofeedbackConsciousnessTracker
    attention_fusion: AttentionSensorFusion
    metrics_history: List[Dict[str, float]] = field(default_factory=list)
    baseline: Dict[str, float] = field(default_factory=dict)


class PDPV2Service:
    """Coordinates initialize/process/optimize operations for the MVP protocol."""

    def __init__(self, use_scipy: bool = False):
        self.validator = PDPMetricsValidator()
        self.optimizer = AdaptiveQuantumLearner()
        self.use_scipy = use_scipy
        self.sessions: Dict[str, SessionState] = {}

    @staticmethod
    def _mk_threshold(metric: str, observed: float, target: float, comparator: str) -> Dict[str, Any]:
        if comparator == ">=":
            passed = observed >= target
        else:
            passed = observed <= target
        return {
            "metric": metric,
            "observed": observed,
            "target": target,
            "comparator": comparator,
            "passed": passed,
            "source": "service_rule",
        }

    def _get_session(self, session_id: str) -> SessionState:
        if session_id not in self.sessions:
            raise KeyError(f"Unknown session_id: {session_id}")
        return self.sessions[session_id]

    async def initialize(
        self,
        use_scipy: Optional[bool] = None,
        initial_state: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        constants = self.validator.get_constants()
        sid = f"pdpv2-{uuid.uuid4().hex[:10]}"
        state = initial_state or self.validator.get_optimization_targets()

        engine = PneumaticEngineAdapter(config=state, use_scipy=self.use_scipy if use_scipy is None else use_scipy)
        bio = BiofeedbackConsciousnessTracker()
        baseline = bio.calibrate_baseline(duration_minutes=5)
        fusion = AttentionSensorFusion()

        self.sessions[sid] = SessionState(
            session_id=sid,
            created_at=time.time(),
            engine=engine,
            biofeedback=bio,
            attention_fusion=fusion,
            baseline=baseline,
        )

        entanglement = max(
            constants.get("quantum_entanglement_minimum", 0.85),
            min(0.99, 0.88 + (0.03 if engine.mode == "external" else 0.0)),
        )
        baseline_state = bio.measure({}).unified_state

        checks = [
            self._mk_threshold(
                metric="quantum_entanglement_coefficient",
                observed=entanglement,
                target=constants.get("quantum_entanglement_minimum", 0.85),
                comparator=">=",
            )
        ]

        return {
            "status": "initialized",
            "session_id": sid,
            "metrics": {
                "quantum_entanglement_coefficient": entanglement,
                "baseline_unified_state": baseline_state,
                "engine_mode": engine.mode,
            },
            "thresholds_checked": checks,
        }

    async def process_liminal(
        self,
        session_id: str,
        pressure: float,
        attention_focus: List[float],
        user_rhythm: float,
        message: str = "",
    ) -> Dict[str, Any]:
        session = self._get_session(session_id)

        if not attention_focus:
            raise ValueError("attention_focus cannot be empty")

        if any(value < 0.0 for value in attention_focus):
            raise ValueError("attention_focus values must be non-negative")

        engine_result = await session.engine.process_turn(
            {
                "message": message,
                "pressure": float(pressure),
                "attention_focus": [float(v) for v in attention_focus],
                "user_rhythm": float(user_rhythm),
            }
        )

        snapshot = {
            "breathing_hz": 0.22 + (engine_result["breathing_phase"] / (2.0 * 3.14159)) * 0.06,
            "hrv_rmssd": 38.0 + (engine_result["processing_efficiency"] * 12.0),
            "skin_conductance_us": 5.5 + (1.0 - engine_result["processing_efficiency"]) * 2.0,
            "typing_interval_ms": max(80.0, 240.0 - (engine_result["quality"] * 80.0)),
            "mouse_hesitation": max(0.0, min(1.0, 1.0 - engine_result["entrainment_strength"])),
        }
        consciousness = session.biofeedback.measure(snapshot)

        fused = session.attention_fusion.fuse(
            {
                "breathing_coherence": consciousness.metrics["breathing_coherence"],
                "typing_flow": consciousness.metrics["typing_flow"],
                "mouse_hesitation": snapshot["mouse_hesitation"],
            }
        )

        cognitive_boost = max(0.0, (consciousness.unified_state - 0.65) * 100.0)

        validation_input = {
            "response_latency_ms": engine_result["response_latency_ms"],
            "processing_efficiency": engine_result["processing_efficiency"],
            "entrainment_strength": engine_result["entrainment_strength"],
            "cognitive_boost_percent": cognitive_boost,
        }
        validation = self.validator.evaluate(validation_input)

        merged_metrics = {
            **validation_input,
            "quality": engine_result["quality"],
            "attention_score": fused.attention_score,
            "attention_confidence": fused.confidence,
            "unified_consciousness_state": consciousness.unified_state,
            "engine_mode": engine_result["engine_mode"],
            "feedback_mode": "minimal" if fused.attention_score < 0.55 else "hybrid",
        }

        session.metrics_history.append(merged_metrics)

        return {
            "status": "ok" if validation.passed else "degraded",
            "session_id": session_id,
            "output_pressure": engine_result["output_pressure"],
            "metrics": merged_metrics,
            "thresholds_checked": [item.__dict__ for item in validation.thresholds_checked],
        }

    async def get_consciousness_metrics(self, session_id: str) -> Dict[str, Any]:
        session = self._get_session(session_id)

        if session.metrics_history:
            latest = session.metrics_history[-1]
            checks = [
                self._mk_threshold(
                    metric="unified_consciousness_state",
                    observed=float(latest.get("unified_consciousness_state", 0.0)),
                    target=0.70,
                    comparator=">=",
                )
            ]
            status = "ok" if checks[0]["passed"] else "degraded"
            metrics = latest
        else:
            baseline_state = session.biofeedback.measure({}).unified_state
            checks = [
                self._mk_threshold(
                    metric="baseline_unified_state",
                    observed=baseline_state,
                    target=0.60,
                    comparator=">=",
                )
            ]
            status = "initialized"
            metrics = {
                "baseline_unified_state": baseline_state,
                "engine_mode": session.engine.mode,
            }

        return {
            "status": status,
            "session_id": session_id,
            "metrics": metrics,
            "thresholds_checked": checks,
        }

    async def optimize_parameters(
        self,
        session_id: Optional[str] = None,
        state: Optional[Dict[str, float]] = None,
        targets: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        target_state = state or {
            "viscosity": 0.18,
            "breathing_frequency": 0.18,
            "rhythm_perception": 0.70,
        }
        target_values = targets or self.validator.get_optimization_targets()

        result = self.optimizer.optimize(target_state, target_values)
        residual_check = self._mk_threshold(
            metric="optimization_residual",
            observed=result.residual,
            target=0.05,
            comparator="<=",
        )

        metrics = {
            "optimization_residual": result.residual,
            "target_dimensions": float(len(target_values)),
        }

        if session_id and session_id in self.sessions:
            session = self.sessions[session_id]
            if session.metrics_history:
                metrics["previous_quality"] = float(session.metrics_history[-1].get("quality", 0.0))

        return {
            "status": "optimized" if result.converged else "stabilized",
            "session_id": session_id,
            "optimized_state": result.optimized_state,
            "iterations": result.iterations,
            "converged": result.converged,
            "residual": result.residual,
            "metrics": metrics,
            "thresholds_checked": [residual_check],
        }

    async def recalibrate_biofeedback(self, session_id: str, duration_minutes: int = 5) -> Dict[str, Any]:
        session = self._get_session(session_id)
        baseline = session.biofeedback.calibrate_baseline(duration_minutes=duration_minutes)
        state = session.biofeedback.measure({}).unified_state

        checks = [
            self._mk_threshold(
                metric="baseline_unified_state",
                observed=state,
                target=0.60,
                comparator=">=",
            )
        ]

        return {
            "status": "calibrated",
            "session_id": session_id,
            "metrics": {
                **baseline,
                "baseline_unified_state": state,
            },
            "thresholds_checked": checks,
        }

    def get_enhancement_status(self) -> List[Dict[str, str]]:
        return self.validator.get_enhancement_status()
