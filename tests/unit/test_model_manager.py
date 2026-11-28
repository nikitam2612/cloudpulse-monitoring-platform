
import backend.analytics.model_manager as model_manager_module


def create_baseline_records():
    """Create five valid baseline telemetry records."""

    return [
        {
            "service_name": "order-service",
            "cpu_usage_percent": 30 + i,
            "memory_usage_percent": 40 + i,
            "response_latency_ms": 100 + i * 5,
            "error_rate_percent": 0.1 + i * 0.01,
        }
        for i in range(5)
    ]


def test_model_manager_saves_trained_model(tmp_path, monkeypatch):
    """Verify that training creates a model file."""

    model_path = tmp_path / "isolation_forest.joblib"
    monkeypatch.setattr(model_manager_module, "MODEL_PATH", model_path)
    monkeypatch.setattr(model_manager_module, "MODEL_DIR", tmp_path)

    manager = model_manager_module.AnomalyModelManager()
    manager.train(create_baseline_records())

    assert model_path.exists()
    assert manager.is_trained is True
    assert manager.baseline_record_count == 5


def test_model_manager_loads_saved_model(tmp_path, monkeypatch):
    """Verify that a new manager loads the previously saved model."""

    model_path = tmp_path / "isolation_forest.joblib"
    monkeypatch.setattr(model_manager_module, "MODEL_PATH", model_path)
    monkeypatch.setattr(model_manager_module, "MODEL_DIR", tmp_path)

    original_manager = model_manager_module.AnomalyModelManager()
    original_manager.train(create_baseline_records())

    # Create a fresh manager to simulate an application restart.
    restored_manager = model_manager_module.AnomalyModelManager()

    assert restored_manager.is_trained is True
    assert restored_manager.baseline_record_count == 5
    assert restored_manager.get_status()["algorithm"] == "Isolation Forest"
