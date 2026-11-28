from pdp_v2_mvp.services.attention_sensor_fusion import AttentionSensorFusion


def test_attention_fusion_confidence_bounds():
    fusion = AttentionSensorFusion()
    state = fusion.fuse(
        {
            "breathing_coherence": 0.82,
            "typing_flow": 0.74,
            "mouse_hesitation": 0.15,
        }
    )

    assert 0.0 <= state.attention_score <= 1.0
    assert 0.0 <= state.confidence <= 1.0
    assert state.attention_label in {"focused", "engaged", "distracted"}
