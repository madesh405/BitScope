
import json

import streamlit as st

from dashboard.services.data_loader import (
    get_report_image,
    load_experiment_report,
    load_metrics,
)


REPORT_IMAGES = [
    (
        "dataset_distribution.png",
        "Dataset Distribution",
        "Distribution of samples across generator categories.",
    ),
    (
        "random_forest_confusion_matrix.png",
        "Random Forest Confusion Matrix",
        "Actual versus predicted generator categories.",
    ),
    (
        "isolation_forest_confusion_matrix.png",
        "Isolation Forest Confusion Matrix",
        "Inlier and anomaly detection results.",
    ),
    (
        "feature_importance.png",
        "Feature Importance",
        "Relative feature importance in the Random Forest model.",
    ),
]


def render():
    st.title("Reports & Verification")
    st.caption(
        "Experiment artifacts, generated visualizations, and "
        "reproducibility information."
    )

    metrics = load_metrics()

    st.markdown("### Experiment summary")

    dataset = metrics["dataset"]
    rf = metrics["random_forest"]
    isolation = metrics["isolation_forest"]

    a, b, c, d = st.columns(4)
    a.metric("Samples", f'{dataset["total_samples"]:,}')
    b.metric("Features", dataset["feature_count"])
    c.metric("RF accuracy", f'{rf["accuracy"] * 100:.2f}%')
    d.metric("IF accuracy", f'{isolation["accuracy"] * 100:.2f}%')

    st.divider()
    st.markdown("### Experiment visualizations")

    for filename, title, description in REPORT_IMAGES:
        image_path = get_report_image(filename)

        if image_path is None:
            st.warning(f"Report image not found: {filename}")
            continue

        st.markdown(f"#### {title}")
        st.caption(description)
        st.image(str(image_path), use_container_width=True)

    st.divider()
    st.markdown("### Experiment report")

    try:
        report = load_experiment_report()
        st.markdown(report)
    except FileNotFoundError as error:
        st.warning(str(error))

    st.divider()
    st.markdown("### Download experiment artifacts")

    try:
        metrics_json = json.dumps(metrics, indent=4)

        st.download_button(
            "Download metrics.json",
            data=metrics_json,
            file_name="metrics.json",
            mime="application/json",
            use_container_width=True,
        )
    except Exception as error:
        st.error(f"Could not prepare metrics download: {error}")

    try:
        report = load_experiment_report()

        st.download_button(
            "Download experiment_report.md",
            data=report,
            file_name="experiment_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
    except FileNotFoundError:
        st.warning("Experiment report is unavailable.")

    st.markdown("### Verification status")

    st.markdown(
        """
        <div class="section-card">
            <div class="section-kicker">Previously verified</div>
            <h3>33 automated tests passed</h3>
            <p>
                This is the last recorded test-suite result, not a
                test execution performed by this dashboard.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Experimental limitations")

    limitations = [
        "Statistical tests do not prove cryptographic unpredictability.",
        "Empirical byte entropy is not cryptographic entropy.",
        "Results depend on the controlled generators and configurations.",
        "Machine-learning predictions do not prove key compromise.",
        "Anomaly detection can produce false positives and false negatives.",
        "Cryptographic demonstrations use disposable local test keys.",
    ]

    for limitation in limitations:
        st.markdown(f"- {limitation}")
