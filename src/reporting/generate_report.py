
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)

DATA_DIR = Path("data/processed")
REPORT_DIR = Path("reports")
SECURE_LABEL = "secure_reference"


def load_results():
    features = pd.read_csv(DATA_DIR / "features.csv")
    rf = pd.read_csv(DATA_DIR / "random_forest_results.csv")
    isolation = pd.read_csv(DATA_DIR / "isolation_forest_results.csv")
    importance = pd.read_csv(DATA_DIR / "feature_importance.csv")

    return features, rf, isolation, importance


def save_dataset_chart(features):
    counts = features.groupby("label").size().sort_values()

    fig, ax = plt.subplots(figsize=(10, 5))
    counts.plot(kind="barh", ax=ax)
    ax.set_title("Dataset Distribution")
    ax.set_xlabel("Number of Samples")
    ax.set_ylabel("Generator Category")
    fig.tight_layout()
    fig.savefig(REPORT_DIR / "dataset_distribution.png", dpi=160)
    plt.close(fig)


def save_confusion_chart(matrix, labels, title, filename):
    matrix = pd.DataFrame(matrix).to_numpy()
    fig, ax = plt.subplots(figsize=(9, 7))
    image = ax.imshow(matrix, interpolation="nearest")
    fig.colorbar(image, ax=ax)

    ax.set(
        xticks=range(len(labels)),
        yticks=range(len(labels)),
        xticklabels=labels,
        yticklabels=labels,
        xlabel="Predicted Label",
        ylabel="Actual Label",
        title=title,
    )

    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")

    threshold = matrix.max() / 2 if matrix.size else 0

    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            ax.text(
                j,
                i,
                str(matrix[i, j]),
                ha="center",
                va="center",
                color="white" if matrix[i, j] > threshold else "black",
            )

    fig.tight_layout()
    fig.savefig(REPORT_DIR / filename, dpi=160)
    plt.close(fig)


def save_feature_chart(importance):
    data = importance.sort_values("importance", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(data["feature"], data["importance"])
    ax.set_title("Random Forest Feature Importance")
    ax.set_xlabel("Importance")
    ax.set_ylabel("Feature")
    fig.tight_layout()
    fig.savefig(REPORT_DIR / "feature_importance.png", dpi=160)
    plt.close(fig)


def calculate_metrics(features, rf, isolation, importance):
    labels = sorted(rf["label"].unique())

    rf_actual = rf["label"]
    rf_predicted = rf["predicted_label"]

    rf_matrix = confusion_matrix(
        rf_actual,
        rf_predicted,
        labels=labels,
    )

    rf_metrics = {
        "accuracy": float(accuracy_score(rf_actual, rf_predicted)),
        "balanced_accuracy": float(
            balanced_accuracy_score(rf_actual, rf_predicted)
        ),
        "macro_f1": float(
            f1_score(rf_actual, rf_predicted, average="macro")
        ),
        "classification_report": classification_report(
            rf_actual,
            rf_predicted,
            output_dict=True,
            zero_division=0,
        ),
        "confusion_matrix": rf_matrix.tolist(),
        "class_order": labels,
    }

    actual_anomalies = isolation["label"] != SECURE_LABEL
    predicted_anomalies = isolation["predicted_anomaly"].astype(bool)

    isolation_matrix = confusion_matrix(
        actual_anomalies,
        predicted_anomalies,
        labels=[False, True],
    )

    isolation_metrics = {
        "accuracy": float(
            accuracy_score(actual_anomalies, predicted_anomalies)
        ),
        "balanced_accuracy": float(
            balanced_accuracy_score(actual_anomalies, predicted_anomalies)
        ),
        "f1": float(
            f1_score(actual_anomalies, predicted_anomalies)
        ),
        "confusion_matrix": isolation_matrix.tolist(),
        "class_order": ["secure_reference", "defective"],
        "detection_by_generator": {},
    }

    grouped = isolation.groupby("label")["predicted_anomaly"]

    for label, values in grouped:
        isolation_metrics["detection_by_generator"][label] = {
            "samples": int(values.count()),
            "detected": int(values.sum()),
            "detection_rate": float(values.mean()),
        }

    dataset_metrics = {
        "total_samples": int(len(features)),
        "training_samples": int((features["split"] == "train").sum()),
        "testing_samples": int((features["split"] == "test").sum()),
        "feature_count": int(len(importance)),
        "samples_by_generator": {
            str(label): int(count)
            for label, count in features["label"].value_counts().items()
        },
    }

    return {
        "dataset": dataset_metrics,
        "random_forest": rf_metrics,
        "isolation_forest": isolation_metrics,
        "top_features": [
            {
                "feature": str(row.feature),
                "importance": float(row.importance),
            }
            for row in importance.sort_values(
                "importance", ascending=False
            ).itertuples()
        ],
    }


def save_markdown_report(metrics):
    dataset = metrics["dataset"]
    rf = metrics["random_forest"]
    isolation = metrics["isolation_forest"]

    lines = [
        "# BitScope Experiment Report",
        "",
        "## Dataset Overview",
        f"- Total samples: {dataset['total_samples']}",
        f"- Training samples: {dataset['training_samples']}",
        f"- Testing samples: {dataset['testing_samples']}",
        f"- Statistical features: {dataset['feature_count']}",
        "",
        "### Generator Distribution",
        "| Generator | Samples |",
        "|---|---:|",
    ]

    for label, count in dataset["samples_by_generator"].items():
        lines.append(f"| {label} | {count} |")

    lines.extend([
        "",
        "## Random Forest",
        f"- Accuracy: {rf['accuracy']:.4f}",
        f"- Balanced accuracy: {rf['balanced_accuracy']:.4f}",
        f"- Macro F1: {rf['macro_f1']:.4f}",
        "",
        "## Isolation Forest",
        f"- Accuracy: {isolation['accuracy']:.4f}",
        f"- Balanced accuracy: {isolation['balanced_accuracy']:.4f}",
        f"- F1: {isolation['f1']:.4f}",
        "",
        "### Detection by Generator",
        "| Generator | Samples | Detected | Detection rate |",
        "|---|---:|---:|---:|",
    ])

    for label, result in isolation["detection_by_generator"].items():
        lines.append(
            f"| {label} | {result['samples']} | "
            f"{result['detected']} | {result['detection_rate']:.2%} |"
        )

    lines.extend([
        "",
        "## Feature Importance",
        "| Feature | Importance |",
        "|---|---:|",
    ])

    for item in metrics["top_features"]:
        lines.append(
            f"| {item['feature']} | {item['importance']:.6f} |"
        )

    lines.extend([
        "",
        "## Limitations",
        "- Statistical patterns do not prove cryptographic unpredictability.",
        "- Results depend on the controlled generators and test configurations.",
        "- Machine-learning predictions do not prove that a key is compromised.",
        "- Anomaly detection can produce false positives.",
        "",
    ])

    (REPORT_DIR / "experiment_report.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    features, rf, isolation, importance = load_results()

    metrics = calculate_metrics(features, rf, isolation, importance)

    labels = metrics["random_forest"]["class_order"]
    rf_matrix = metrics["random_forest"]["confusion_matrix"]
    isolation_matrix = metrics["isolation_forest"]["confusion_matrix"]

    save_dataset_chart(features)

    save_confusion_chart(
        rf_matrix,
        labels,
        "Random Forest Confusion Matrix",
        "random_forest_confusion_matrix.png",
    )

    save_confusion_chart(
        isolation_matrix,
        ["Secure Reference", "Defective"],
        "Isolation Forest Confusion Matrix",
        "isolation_forest_confusion_matrix.png",
    )

    save_feature_chart(importance)

    with (REPORT_DIR / "metrics.json").open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    save_markdown_report(metrics)

    print("========== BITSCOPE REPORT ==========")
    print(f"Dataset samples: {metrics['dataset']['total_samples']}")
    print(f"Features: {metrics['dataset']['feature_count']}")
    print(
        f"Random Forest accuracy: "
        f"{metrics['random_forest']['accuracy']:.4f}"
    )
    print(
        f"Random Forest macro F1: "
        f"{metrics['random_forest']['macro_f1']:.4f}"
    )
    print(
        f"Isolation Forest accuracy: "
        f"{metrics['isolation_forest']['accuracy']:.4f}"
    )
    print(
        f"Isolation Forest F1: "
        f"{metrics['isolation_forest']['f1']:.4f}"
    )
    print(f"\nReports saved in: {REPORT_DIR.resolve()}")


if __name__ == "__main__":
    main()
