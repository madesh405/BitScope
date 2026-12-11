import streamlit as st

from dashboard.services.data_loader import load_metrics


def metric_card(label, value, caption):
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


def render():
    metrics = load_metrics()
    dataset = metrics["dataset"]
    rf = metrics["random_forest"]
    isolation = metrics["isolation_forest"]

    st.markdown("## Cryptographic Randomness Analysis")
    st.markdown(
        "An experimental laboratory for detecting statistical defects "
        "and evaluating their potential cryptographic implications."
    )

    st.markdown(
        """
        <div class="disclaimer">
            <strong>Scientific limitation:</strong>
            Statistical tests and machine-learning predictions identify
            patterns in observed data. They do not prove that a sequence
            is unpredictable, establish cryptographic security, or prove
            that a cryptographic key has been compromised.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Experiment at a glance")

    cols = st.columns(4)
    values = [
        (
            "DATASET",
            f'{dataset["total_samples"]:,}',
            f'{dataset["training_samples"]} train · {dataset["testing_samples"]} test',
        ),
        (
            "RANDOM FOREST",
            f'{rf["accuracy"] * 100:.2f}%',
            "Test accuracy",
        ),
        (
            "ISOLATION FOREST",
            f'{isolation["accuracy"] * 100:.2f}%',
            "Test accuracy",
        ),
        (
            "FEATURE SET",
            str(dataset["feature_count"]),
            "Extracted sequence features",
        ),
    ]

    for col, (label, value, caption) in zip(cols, values):
        with col:
            metric_card(label, value, caption)

    st.markdown("### Key experimental findings")

    left, right = st.columns(2)

    with left:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-kicker">Classification result</div>
                <h3>Defective-pattern detection</h3>
                <p>
                    The Random Forest correctly identified all test samples
                    in four deliberately defective generator categories:
                    biased, correlated, reduced-space, and repeating.
                </p>
                <p class="status-good">100% recall in those four test categories</p>
                <p>
                    This result is specific to the controlled generators
                    and held-out configurations in this experiment.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-kicker">Important limitation</div>
                <h3>Secure vs. weak-seed ambiguity</h3>
                <p>
                    The model frequently confused the secure reference
                    generator with the weak-seed generator.
                </p>
                <p class="status-warn">Secure-reference recall: 42%</p>
                <p>
                    This demonstrates why statistical appearance alone
                    cannot establish whether a source is cryptographically
                    secure.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Research workflow")

    steps = [
        ("01", "Generate", "Create reference and deliberately defective sequences."),
        ("02", "Extract", "Calculate 17 statistical and structural features."),
        ("03", "Evaluate", "Compare supervised classification and anomaly detection."),
        ("04", "Demonstrate", "Explore controlled RSA and ECDSA failure scenarios."),
    ]

    cols = st.columns(4)
    for col, (number, title, description) in zip(cols, steps):
        with col:
            st.markdown(
                f"""
                <div class="section-card">
                    <div class="section-kicker">{number}</div>
                    <h3>{title}</h3>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.caption(
        "Feature-set comparison: adding three byte-level features improved "
        "Random Forest accuracy by 8.15 percentage points over the earlier "
        "14-feature baseline. This is a historical experiment comparison, "
        "not a live dashboard metric."
    )