
import pandas as pd

from src.reporting.generate_report import (
    calculate_metrics,
    save_confusion_chart,
    save_markdown_report,
)


def sample_data():
    features = pd.DataFrame({
        "label": ["secure_reference", "weak_seed"],
        "split": ["train", "test"],
    })

    rf = pd.DataFrame({
        "label": ["secure_reference", "weak_seed"],
        "predicted_label": ["secure_reference", "secure_reference"],
    })

    isolation = pd.DataFrame({
        "label": ["secure_reference", "weak_seed"],
        "predicted_anomaly": [False, True],
    })

    importance = pd.DataFrame({
        "feature": ["ones_ratio", "byte_entropy"],
        "importance": [0.6, 0.4],
    })

    return features, rf, isolation, importance


def test_calculate_metrics():
    features, rf, isolation, importance = sample_data()

    metrics = calculate_metrics(features, rf, isolation, importance)

    assert metrics["dataset"]["total_samples"] == 2
    assert metrics["dataset"]["training_samples"] == 1
    assert metrics["dataset"]["testing_samples"] == 1
    assert metrics["dataset"]["feature_count"] == 2

    assert metrics["random_forest"]["accuracy"] == 0.5
    assert metrics["isolation_forest"]["accuracy"] == 1.0

    assert metrics["isolation_forest"]["detection_by_generator"]["weak_seed"]["detected"] == 1


def test_save_confusion_chart(tmp_path, monkeypatch):
    import src.reporting.generate_report as report

    monkeypatch.setattr(report, "REPORT_DIR", tmp_path)

    save_confusion_chart(
        [[5, 1], [2, 4]],
        ["secure_reference", "weak_seed"],
        "Test Confusion Matrix",
        "test_matrix.png",
    )

    assert (tmp_path / "test_matrix.png").exists()


def test_save_markdown_report(tmp_path, monkeypatch):
    import src.reporting.generate_report as report

    monkeypatch.setattr(report, "REPORT_DIR", tmp_path)

    features, rf, isolation, importance = sample_data()
    metrics = calculate_metrics(features, rf, isolation, importance)

    save_markdown_report(metrics)

    output = (tmp_path / "experiment_report.md").read_text(
        encoding="utf-8"
    )

    assert "# BitScope Experiment Report" in output
    assert "Random Forest" in output
    assert "Isolation Forest" in output
    assert "Limitations" in output
