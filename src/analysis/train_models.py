
from pathlib import Path
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, classification_report, confusion_matrix

INPUT_FILE = Path("data/processed/features.csv")
OUTPUT_DIR = Path("data/processed")
TARGET = "label"
METADATA = [
    "sample_id", "label", "split", "config_id",
    "generator_config", "seed_metadata", "sequence_sha256"
]

def load_data():
    df = pd.read_csv(INPUT_FILE)
    train = df[df["split"] == "train"].copy()
    test = df[df["split"] == "test"].copy()
    features = [c for c in df.columns if c not in METADATA]
    if not features:
        raise ValueError("No numeric features found.")
    return train, test, features

def evaluate_random_forest(train, test, features):
    model = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
    model.fit(train[features], train[TARGET])
    predictions = model.predict(test[features])
    results = test[["sample_id", "label", "config_id"]].copy()
    results["predicted_label"] = predictions
    results.to_csv(OUTPUT_DIR / "random_forest_results.csv", index=False)

    print("\n========== RANDOM FOREST ==========")
    print(f"Accuracy: {accuracy_score(test[TARGET], predictions):.4f}")
    print(f"Balanced accuracy: {balanced_accuracy_score(test[TARGET], predictions):.4f}")
    print(f"Macro F1: {f1_score(test[TARGET], predictions, average='macro'):.4f}")
    print("\nClassification report:")
    print(classification_report(test[TARGET], predictions, zero_division=0))
    print("Confusion matrix:")
    labels = sorted(test[TARGET].unique())
    print(pd.DataFrame(
        confusion_matrix(test[TARGET], predictions, labels=labels),
        index=labels,
        columns=labels
    ))

    importance = pd.DataFrame({
        "feature": features,
        "importance": model.feature_importances_
    }).sort_values("importance", ascending=False)
    importance.to_csv(OUTPUT_DIR / "feature_importance.csv", index=False)
    print("\nTop features:")
    print(importance.head(10).to_string(index=False))
    return model

def evaluate_isolation_forest(train, test, features):
    secure = train[train[TARGET] == "secure_reference"]
    if secure.empty:
        raise ValueError("No secure_reference training samples found.")

    model = IsolationForest(
        n_estimators=300,
        contamination="auto",
        random_state=42
    )
    model.fit(secure[features])

    scores = model.decision_function(test[features])
    predictions = model.predict(test[features])
    anomalies = predictions == -1
    actual_anomalies = test[TARGET] != "secure_reference"

    print("\n========== ISOLATION FOREST ==========")
    print(f"Secure training samples: {len(secure)}")
    print(f"Test samples: {len(test)}")
    print(f"Anomaly detection accuracy: {accuracy_score(actual_anomalies, anomalies):.4f}")
    print(f"Anomaly detection F1: {f1_score(actual_anomalies, anomalies):.4f}")
    print(f"Anomaly detection balanced accuracy: {balanced_accuracy_score(actual_anomalies, anomalies):.4f}")

    results = test[["sample_id", "label", "config_id"]].copy()
    results["anomaly_score"] = scores
    results["predicted_anomaly"] = anomalies
    results.to_csv(OUTPUT_DIR / "isolation_forest_results.csv", index=False)

    print("\nAnomaly detection by class:")
    print(results.groupby("label")["predicted_anomaly"].agg(
        samples="count",
        detected="sum",
        detection_rate="mean"
    ).to_string())

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    train, test, features = load_data()

    print("========== DATASET ==========")
    print(f"Training samples: {len(train)}")
    print(f"Testing samples: {len(test)}")
    print(f"Numeric features: {len(features)}")
    print("Features:", ", ".join(features))

    evaluate_random_forest(train, test, features)
    evaluate_isolation_forest(train, test, features)

if __name__ == "__main__":
    main()
