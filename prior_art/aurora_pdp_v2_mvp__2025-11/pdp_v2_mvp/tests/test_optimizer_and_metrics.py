from pdp_v2_mvp.services.adaptive_quantum_learner import AdaptiveQuantumLearner
from pdp_v2_mvp.services.metrics_validator import PDPMetricsValidator


def test_optimizer_improves_target_metric_or_stabilizes():
    learner = AdaptiveQuantumLearner(learning_rate=0.4, max_iterations=40, tolerance=1e-3)

    state = {"viscosity": 0.25, "breathing_frequency": 0.15, "rhythm_perception": 0.65}
    targets = {"viscosity": 0.10, "breathing_frequency": 0.25, "rhythm_perception": 0.80}

    initial_error = sum(abs(state[k] - targets[k]) for k in targets)
    result = learner.optimize(state, targets)
    final_error = sum(abs(result.optimized_state[k] - targets[k]) for k in targets)

    assert final_error <= initial_error
    assert result.converged or result.iterations == learner.max_iterations


def test_metric_thresholds_from_csv():
    validator = PDPMetricsValidator()
    metrics = {
        "response_latency_ms": 8.0,
        "processing_efficiency": 0.90,
        "entrainment_strength": 0.75,
        "cognitive_boost_percent": 12.0,
    }

    report = validator.evaluate(metrics)
    assert report.passed
    assert len(report.thresholds_checked) == 4
