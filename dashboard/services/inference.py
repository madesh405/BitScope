import pandas as pd
import streamlit as st
from sklearn.ensemble import IsolationForest, RandomForestClassifier

from dashboard.services.data_loader import load_features

FEATURE_COLUMNS = (
    "sequence_length",
    "ones_ratio",
    "zeros_ratio",
    "monobit_statistic",
    "runs_count",
    "transition_ratio",
    "lag1_correlation",
    "block_frequency_variance",
    "repeated_pair_ratio",
    "longest_run",
    "lag2_correlation",
    "lag3_correlation",
    "lag4_correlation",
    "lag8_correlation",
    "four_bit_repetition_ratio",
    "unique_byte_ratio",
    "byte_entropy",
)


@st.cache_resource
def load_fitted_models():
    data = load_features()

    missing = [column for column in FEATURE_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError(f"Missing model features: {missing}")

    if not {"label", "split"}.issubset(data.columns):
        raise ValueError("Dataset must contain label and split columns.")

    train = data[data["split"] == "train"].copy()

    if len(train) != 330:
        raise ValueError(f"Expected 330 training samples, found {len(train)}.")

    x_train = train.loc[:, list(FEATURE_COLUMNS)]
    y_train = train["label"]

    random_forest = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    random_forest.fit(x_train, y_train)

    secure_train = train[train["label"] == "secure_reference"]

    if len(secure_train) != 50:
        raise ValueError(
            f"Expected 50 secure training samples, found {len(secure_train)}."
        )

    isolation_forest = IsolationForest(
        n_estimators=300,
        contamination="auto",
        random_state=42,
    )
    isolation_forest.fit(secure_train.loc[:, list(FEATURE_COLUMNS)])

    return random_forest, isolation_forest


def predict_sequence(features):
    if len(features) != len(FEATURE_COLUMNS):
        raise ValueError(
            f"Expected {len(FEATURE_COLUMNS)} features, received {len(features)}."
        )

    row = pd.DataFrame(
        [[features[column] for column in FEATURE_COLUMNS]],
        columns=FEATURE_COLUMNS,
    )

    random_forest, isolation_forest = load_fitted_models()

    rf_label = random_forest.predict(row)[0]
    rf_probabilities = random_forest.predict_proba(row)[0]

    probability_by_class = {
        str(label): float(probability)
        for label, probability in zip(
            random_forest.classes_,
            rf_probabilities,
        )
    }

    if_prediction = int(isolation_forest.predict(row)[0])
    if_score = float(isolation_forest.decision_function(row)[0])

    rf_says_secure = rf_label == "secure_reference"
    if_says_secure = if_prediction == 1

    return {
        "random_forest_label": str(rf_label),
        "random_forest_probabilities": probability_by_class,
        "isolation_forest_prediction": if_prediction,
        "isolation_forest_label": (
            "Inlier" if if_prediction == 1 else "Anomaly"
        ),
        "isolation_forest_score": if_score,
        "models_agree": rf_says_secure == if_says_secure,
        "rf_says_secure": rf_says_secure,
        "if_says_secure": if_says_secure,
    }