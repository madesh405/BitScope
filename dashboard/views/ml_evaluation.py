
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.services.data_loader import load_metrics


def render_metric(label, value, caption):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def confusion_chart(matrix, labels, title):
    matrix = np.asarray(matrix)

    fig = go.Figure(
        data=go.Heatmap(
            z=matrix,
            x=labels,
            y=labels,
            colorscale=[
                [0, "#111827"],
                [0.5, "#075985"],
                [1, "#38BDF8"],
            ],
            text=matrix,
            texttemplate="%{text}",
            textfont={"size": 13, "color": "white"},
            hovertemplate=(
                "Actual: %{y}<br>"
                "Predicted: %{x}<br>"
                "Samples: %{z}<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title=title,
        template="plotly_dark",
        xaxis_title="Predicted class",
        yaxis_title="Actual class",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=55, b=20),
    )
    fig.update_yaxes(autorange="reversed")
    return fig


def render_classification_report(report):
    rows = []

    for label, values in report.items():
        if not isinstance(values, dict):
            continue

        rows.append({
            "Class": label,
            "Precision": values.get("precision", 0),
            "Recall": values.get("recall", 0),
            "F1-score": values.get("f1-score", 0),
            "Support": values.get("support", 0),
        })

    if rows:
        df = pd.DataFrame(rows)
        for column in ["Precision", "Recall", "F1-score"]:
            df[column] = df[column].map(lambda value: f"{value:.3f}")
        st.dataframe(df, use_container_width=True, hide_index=True)


def render():
    metrics = load_metrics()
    rf = metrics["random_forest"]
    isolation = metrics["isolation_forest"]

    st.title("Machine Learning Evaluation")
    st.caption(
        "Comparative evaluation of supervised classification "
        "and one-class anomaly detection."
    )

    st.info(
        "Both models were evaluated using the held-out test split. "
        "These results measure performance on this controlled dataset, "
        "not the cryptographic security of arbitrary random sequences."
    )

    st.markdown("### Model performance")

    cols = st.columns(4)
    values = [
        ("RF accuracy", rf["accuracy"], "Random Forest"),
        ("RF balanced accuracy", rf["balanced_accuracy"], "Random Forest"),
        ("IF accuracy", isolation["accuracy"], "Isolation Forest"),
        ("IF F1-score", isolation["f1"], "Isolation Forest"),
    ]

    for col, (label, value, caption) in zip(cols, values):
        with col:
            render_metric(label, f"{value * 100:.2f}%", caption)

    left, right = st.columns(2)

    with left:
        st.markdown("### Random Forest")
        st.markdown(
            f"**Macro F1:** {rf['macro_f1'] * 100:.2f}%"
        )
        st.caption(
            "Supervised six-class classification trained on labelled "
            "generator samples."
        )

    with right:
        st.markdown("### Isolation Forest")
        st.markdown(
            f"**Balanced accuracy:** "
            f"{isolation['balanced_accuracy'] * 100:.2f}%"
        )
        st.caption(
            "One-class anomaly detection fitted only on secure-reference "
            "training samples."
        )

    st.divider()
    st.markdown("### Confusion matrices")

    rf_labels = rf["class_order"]
    if_labels = isolation["class_order"]

    left, right = st.columns(2)

    with left:
        st.plotly_chart(
            confusion_chart(
                rf["confusion_matrix"],
                rf_labels,
                "Random Forest — six-class classification",
            ),
            use_container_width=True,
        )

    with right:
        st.plotly_chart(
            confusion_chart(
                isolation["confusion_matrix"],
                if_labels,
                "Isolation Forest — anomaly detection",
            ),
            use_container_width=True,
        )

    st.caption(
        "Rows represent actual classes; columns represent predicted classes. "
        "Diagonal cells are correct predictions."
    )

    st.divider()
    st.markdown("### Random Forest classification report")

    render_classification_report(rf["classification_report"])

    st.divider()
    st.markdown("### Feature importance")

    features = pd.DataFrame(metrics["top_features"])

    if not features.empty:
        features = features.sort_values("importance", ascending=True)

        fig = px.bar(
            features,
            x="importance",
            y="feature",
            orientation="h",
            template="plotly_dark",
            title="Most influential features in Random Forest",
            labels={
                "importance": "Feature importance",
                "feature": "Extracted feature",
            },
            text_auto=".3f",
        )
        fig.update_traces(marker_color="#38BDF8")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="",
            xaxis_title="Importance",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Feature importance describes the model's contribution patterns. "
        "It does not establish causation or prove that an individual "
        "feature determines cryptographic security."
    )

    st.divider()
    st.markdown("### Secure-reference vs. weak-seed ambiguity")

    if "secure_reference" in rf_labels and "weak_seed" in rf_labels:
        matrix = np.asarray(rf["confusion_matrix"])
        secure_index = rf_labels.index("secure_reference")
        weak_index = rf_labels.index("weak_seed")

        secure_total = int(matrix[secure_index].sum())
        weak_total = int(matrix[weak_index].sum())

        secure_correct = int(matrix[secure_index, secure_index])
        weak_correct = int(matrix[weak_index, weak_index])

        secure_as_weak = int(matrix[secure_index, weak_index])
        weak_as_secure = int(matrix[weak_index, secure_index])

        a, b = st.columns(2)

        with a:
            render_metric(
                "Secure-reference recall",
                f"{secure_correct / secure_total * 100:.1f}%",
                f"{secure_correct} correctly classified out of {secure_total}",
            )

        with b:
            render_metric(
                "Weak-seed recall",
                f"{weak_correct / weak_total * 100:.1f}%",
                f"{weak_correct} correctly classified out of {weak_total}",
            )

        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-kicker">Observed confusion</div>
                <h3>Overlapping statistical characteristics</h3>
                <p>
                    Secure-reference samples predicted as weak-seed:
                    <strong>{secure_as_weak}</strong>
                </p>
                <p>
                    Weak-seed samples predicted as secure-reference:
                    <strong>{weak_as_secure}</strong>
                </p>
                <p>
                    The model struggles to distinguish these two sources
                    using the extracted features. This illustrates a
                    limitation of statistical classification: a sequence
                    that looks statistically plausible is not necessarily
                    generated by a cryptographically secure source.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Interpretation")

    st.markdown(
        """
        - **Random Forest** learns distinctions among the six labelled
          generator categories.
        - **Isolation Forest** learns the feature distribution of the
          secure-reference training subset and flags deviations.
        - **Neither model** establishes unpredictability or guarantees
          resistance to cryptographic attacks.
        - Results are specific to the dataset, feature extraction process,
          generator configurations, and evaluation split used here.
        """
    )
