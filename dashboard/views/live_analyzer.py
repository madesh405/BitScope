
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.services.inference import predict_sequence
from src.analysis.features import extract_features
from src.generators.sources import GENERATORS


GENERATOR_OPTIONS = {
    "Secure reference (OS CSPRNG)": "secure_reference",
    "Weak seed (Python PRNG)": "weak_seed",
    "Biased sequence": "biased",
    "Repeating pattern": "repeating",
    "Correlated sequence": "correlated",
    "Reduced output space": "reduced_space",
}


def generate_sequence(generator, length, seed, p_one, pattern,
                      stay_probability, space_bits):
    if generator == "secure_reference":
        return GENERATORS[generator](length)

    if generator == "weak_seed":
        return GENERATORS[generator](length, seed=seed)

    if generator == "biased":
        return GENERATORS[generator](
            length, p_one=p_one, seed=seed
        )

    if generator == "repeating":
        return GENERATORS[generator](
            length, pattern=pattern
        )

    if generator == "correlated":
        return GENERATORS[generator](
            length,
            stay_probability=stay_probability,
            seed=seed,
        )

    if generator == "reduced_space":
        return GENERATORS[generator](
            length,
            seed=seed,
            space_bits=space_bits,
        )

    raise ValueError("Unknown generator selected.")


def make_bit_matrix(bits, width=64):
    values = np.array([int(bit) for bit in bits], dtype=float)
    rows = int(np.ceil(len(values) / width))
    matrix = np.full((rows, width), np.nan)
    matrix.flat[:len(values)] = values
    return matrix


def calculate_autocorrelation(bits, max_lag=64):
    values = np.array([int(bit) for bit in bits], dtype=float)
    values -= values.mean()

    denominator = np.dot(values, values)

    if denominator == 0:
        return pd.DataFrame({
            "Lag": range(1, max_lag + 1),
            "Correlation": [0.0] * max_lag,
        })

    correlations = []

    for lag in range(1, max_lag + 1):
        numerator = np.dot(values[:-lag], values[lag:])
        correlations.append(numerator / denominator)

    return pd.DataFrame({
        "Lag": range(1, max_lag + 1),
        "Correlation": correlations,
    })


def render_feature_metrics(features):
    items = [
        ("Ones ratio", f"{features['ones_ratio']:.4f}"),
        ("Runs", f"{features['runs_count']:,}"),
        ("Transitions", f"{features['transition_ratio']:.4f}"),
        ("Longest run", str(features["longest_run"])),
        ("Unique byte ratio", f"{features['unique_byte_ratio']:.4f}"),
        ("Empirical byte entropy", f"{features['byte_entropy']:.4f} bits"),
    ]

    cols = st.columns(3)

    for col, (label, value) in zip(cols, items):
        with col:
            st.metric(label, value)


def render_visualizations(bits, features):
    st.markdown("### Sequence visualizations")

    left, right = st.columns(2)

    with left:
        matrix = make_bit_matrix(bits)

        fig = go.Figure(
            go.Heatmap(
                z=matrix,
                colorscale=[
                    [0, "#0F172A"],
                    [1, "#38BDF8"],
                ],
                zmin=0,
                zmax=1,
                showscale=False,
                hovertemplate="Bit: %{z}<extra></extra>",
            )
        )

        fig.update_layout(
            title="Bitstream structure (64 bits per row)",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Position in row",
            yaxis_title="Row",
            height=360,
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        complete_bytes = len(bits) // 8
        byte_values = [
            int(bits[i:i + 8], 2)
            for i in range(0, complete_bytes * 8, 8)
        ]

        if byte_values:
            byte_df = pd.DataFrame({"Byte value": byte_values})

            fig = px.histogram(
                byte_df,
                x="Byte value",
                nbins=64,
                title="Observed byte-value distribution",
                template="plotly_dark",
                labels={"count": "Occurrences"},
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=360,
            )
            st.plotly_chart(fig, use_container_width=True)

            st.caption(
                f"Uses {complete_bytes:,} complete bytes. "
                f"The final {len(bits) % 8} bit(s), if any, are excluded."
            )

    st.markdown("### Autocorrelation")

    autocorrelation = calculate_autocorrelation(bits)

    fig = px.bar(
        autocorrelation,
        x="Lag",
        y="Correlation",
        title="Bit autocorrelation across lags 1–64",
        template="plotly_dark",
    )
    fig.add_hline(y=0, line_dash="dash", line_color="#94A3B8")
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=350,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Extracted feature profile")

    feature_df = pd.DataFrame({
        "Feature": list(features.keys()),
        "Value": list(features.values()),
    })

    st.dataframe(
        feature_df,
        use_container_width=True,
        hide_index=True,
    )


def render_model_predictions(features):
    st.markdown("### Machine learning inference")

    if features["sequence_length"] != 4096:
        st.warning(
            "Model inference is enabled only for 4096-bit sequences. "
            "The models were trained using sequences of this length. "
            "Feature analysis remains available for other lengths."
        )
        return

    try:
        results = predict_sequence(features)
    except Exception as error:
        st.error(f"Model inference failed: {error}")
        return

    left, right = st.columns(2)

    with left:
        st.markdown("#### Random Forest")
        st.metric(
            "Predicted generator class",
            results["random_forest_label"].replace("_", " ").title(),
        )

        probabilities = pd.DataFrame(
            [
                {"Class": label.replace("_", " ").title(),
                 "Model score": probability}
                for label, probability in
                results["random_forest_probabilities"].items()
            ]
        ).sort_values("Model score", ascending=True)

        fig = px.bar(
            probabilities,
            x="Model score",
            y="Class",
            orientation="h",
            title="Class probability scores",
            template="plotly_dark",
            text_auto=".1%",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_range=[0, 1],
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("#### Isolation Forest")

        if_label = results["isolation_forest_label"]
        st.metric("Anomaly decision", if_label)

        score = results["isolation_forest_score"]
        st.metric("Decision function score", f"{score:.5f}")

        if score >= 0:
            st.success(
                "The sample lies on the inlier side of the fitted "
                "Isolation Forest decision boundary."
            )
        else:
            st.warning(
                "The sample lies on the anomaly side of the fitted "
                "Isolation Forest decision boundary."
            )

        st.caption(
            "A higher decision score is more inlier-like. "
            "The score is not a probability."
        )

    st.markdown("### Model comparison")

    if results["models_agree"]:
        st.success("The two models agree on the secure vs. non-secure distinction.")
    else:
        st.warning("The two models disagree on the secure vs. non-secure distinction.")

    comparison = pd.DataFrame([
        {
            "Model": "Random Forest",
            "Interpretation": (
                "Secure reference"
                if results["rf_says_secure"]
                else "Defective category"
            ),
        },
        {
            "Model": "Isolation Forest",
            "Interpretation": (
                "Inlier"
                if results["if_says_secure"]
                else "Anomaly"
            ),
        },
    ])

    st.dataframe(comparison, use_container_width=True, hide_index=True)

    st.caption(
        "Random Forest probabilities represent model class scores, "
        "not probabilities that a sequence is cryptographically secure. "
        "An inlier prediction does not prove unpredictability."
    )


def render():
    st.title("Live Sequence Analyzer")
    st.caption(
        "Generate or enter a binary sequence and examine its statistical "
        "features and machine-learning predictions."
    )

    st.info(
        "This is an experimental analysis tool. Do not enter passwords, "
        "private keys, production secrets, or other sensitive material."
    )

    mode = st.radio(
        "Sequence source",
        ["Built-in generator", "Custom binary sequence"],
        horizontal=True,
    )

    bits = None

    if mode == "Built-in generator":
        with st.container(border=True):
            st.markdown("### Generator configuration")

            generator_label = st.selectbox(
                "Select generator",
                list(GENERATOR_OPTIONS.keys()),
            )
            generator = GENERATOR_OPTIONS[generator_label]

            length = st.select_slider(
                "Sequence length (bits)",
                options=[1024, 2048, 4096, 8192],
                value=4096,
            )

            seed = 7
            p_one = 0.8
            pattern = "10110010"
            stay_probability = 0.9
            space_bits = 4

            if generator in {
                "weak_seed", "biased", "correlated", "reduced_space"
            }:
                seed = st.number_input(
                    "Seed",
                    min_value=0,
                    max_value=2**32 - 1,
                    value=7,
                    step=1,
                )

            if generator == "biased":
                p_one = st.slider(
                    "Probability of a 1",
                    min_value=0.05,
                    max_value=0.95,
                    value=0.80,
                    step=0.05,
                )

            if generator == "repeating":
                pattern = st.text_input(
                    "Repeating binary pattern",
                    value="10110010",
                )

            if generator == "correlated":
                stay_probability = st.slider(
                    "Probability of retaining previous bit",
                    min_value=0.05,
                    max_value=0.99,
                    value=0.90,
                    step=0.01,
                )

            if generator == "reduced_space":
                space_bits = st.selectbox(
                    "Reduced token size (bits)",
                    [1, 2, 3, 4, 8],
                    index=3,
                )

            if st.button("Generate and analyze", type="primary"):
                try:
                    generated = generate_sequence(
                        generator,
                        length,
                        seed,
                        p_one,
                        pattern,
                        stay_probability,
                        space_bits,
                    )
                    st.session_state["analysis_bits"] = generated
                    st.session_state["analysis_source"] = generator_label
                except Exception as error:
                    st.error(f"Generation failed: {error}")

    else:
        st.markdown("### Enter a custom binary sequence")

        custom_bits = st.text_area(
            "Binary input",
            placeholder="Example: 1011001010110010...",
            height=150,
            max_chars=16384,
            help="Whitespace is ignored. Only 0 and 1 are accepted.",
        )

        if st.button("Analyze custom sequence", type="primary"):
            cleaned = "".join(custom_bits.split())

            if not cleaned:
                st.error("Enter a non-empty binary sequence.")
            elif set(cleaned) - {"0", "1"}:
                st.error("The sequence must contain only 0 and 1.")
            else:
                st.session_state["analysis_bits"] = cleaned
                st.session_state["analysis_source"] = "Custom input"

    bits = st.session_state.get("analysis_bits")

    if not bits:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-kicker">Awaiting input</div>
                <h3>No sequence analyzed yet</h3>
                <p>
                    Select a built-in generator or enter a custom binary
                    sequence to begin.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.divider()
    st.markdown("## Analysis results")

    st.caption(
        f"Source: {st.session_state.get('analysis_source', 'Unknown')} "
        f"· Length: {len(bits):,} bits"
    )

    try:
        features = extract_features(bits)
    except Exception as error:
        st.error(f"Feature extraction failed: {error}")
        return

    render_feature_metrics(features)

    render_visualizations(bits, features)

    st.divider()
    render_model_predictions(features)

    with st.expander("View raw sequence"):
        preview_length = min(len(bits), 2048)
        st.code(bits[:preview_length], language=None)
        if len(bits) > preview_length:
            st.caption(
                f"Showing first {preview_length:,} of {len(bits):,} bits."
            )
