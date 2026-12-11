
import plotly.express as px
import streamlit as st

from dashboard.services.data_loader import load_features

LABELS = {
    "secure_reference": "Secure Reference",
    "weak_seed": "Weak Seed",
    "biased": "Biased",
    "repeating": "Repeating",
    "correlated": "Correlated",
    "reduced_space": "Reduced Space",
}

FEATURE_GROUPS = {
    "Basic frequency": [
        "sequence_length",
        "ones_ratio",
        "zeros_ratio",
        "monobit_statistic",
    ],
    "Sequence structure": [
        "runs_count",
        "transition_ratio",
        "longest_run",
        "repeated_pair_ratio",
        "four_bit_repetition_ratio",
    ],
    "Correlation": [
        "lag1_correlation",
        "lag2_correlation",
        "lag3_correlation",
        "lag4_correlation",
        "lag8_correlation",
    ],
    "Block and byte analysis": [
        "block_frequency_variance",
        "unique_byte_ratio",
        "byte_entropy",
    ],
}


def render():
    df = load_features()

    st.title("Dataset & Feature Explorer")
    st.caption(
        "Explore the generated sequence dataset, experimental splits, "
        "generator configurations, and extracted features."
    )

    st.info(
        "The dataset contains 600 controlled samples. Training and testing "
        "are separated by generator configuration where applicable."
    )

    st.markdown("### Dataset composition")

    a, b, c = st.columns(3)
    a.metric("Total samples", f"{len(df):,}")
    b.metric("Training samples", f"{(df['split'] == 'train').sum():,}")
    c.metric("Testing samples", f"{(df['split'] == 'test').sum():,}")

    st.markdown("### Samples by generator")

    distribution = (
        df.groupby(["label", "split"])
        .size()
        .reset_index(name="samples")
    )
    distribution["generator"] = distribution["label"].map(LABELS)

    fig = px.bar(
        distribution,
        x="generator",
        y="samples",
        color="split",
        barmode="group",
        color_discrete_map={
            "train": "#38BDF8",
            "test": "#10B981",
        },
        labels={
            "generator": "Generator",
            "samples": "Number of samples",
            "split": "Dataset split",
        },
        template="plotly_dark",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="Split",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Generator configuration coverage")

    config_data = (
        df.groupby(["label", "split"])["config_id"]
        .nunique()
        .reset_index(name="configurations")
    )
    config_data["generator"] = config_data["label"].map(LABELS)

    fig2 = px.bar(
        config_data,
        x="generator",
        y="configurations",
        color="split",
        barmode="group",
        text="configurations",
        template="plotly_dark",
        labels={
            "generator": "Generator",
            "configurations": "Unique configurations",
            "split": "Dataset split",
        },
    )
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### Feature explorer")

    group = st.selectbox(
        "Feature category",
        list(FEATURE_GROUPS.keys()),
    )
    available = [
        name for name in FEATURE_GROUPS[group] if name in df.columns
    ]

    feature = st.selectbox("Select feature", available)

    left, right = st.columns(2)

    with left:
        fig3 = px.box(
            df,
            x="label",
            y=feature,
            color="label",
            template="plotly_dark",
            title=f"{feature} by generator",
            labels={"label": "Generator", "value": feature},
        )
        fig3.update_layout(
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig3, use_container_width=True)

    with right:
        fig4 = px.histogram(
            df,
            x=feature,
            color="label",
            barmode="overlay",
            opacity=0.7,
            template="plotly_dark",
            title=f"Distribution of {feature}",
        )
        fig4.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("### Feature reference")

    descriptions = {
        "ones_ratio": "Fraction of bits equal to 1.",
        "zeros_ratio": "Fraction of bits equal to 0.",
        "monobit_statistic": "Standardized imbalance between ones and zeros.",
        "runs_count": "Number of consecutive-bit runs.",
        "transition_ratio": "Fraction of adjacent bits that change.",
        "lag1_correlation": "Correlation between adjacent bits.",
        "block_frequency_variance": "Variation in one-bit frequency across complete blocks.",
        "repeated_pair_ratio": "Frequency of repeated adjacent bit pairs.",
        "longest_run": "Length of the longest uninterrupted run.",
        "lag2_correlation": "Correlation between bits two positions apart.",
        "lag3_correlation": "Correlation between bits three positions apart.",
        "lag4_correlation": "Correlation between bits four positions apart.",
        "lag8_correlation": "Correlation between bits eight positions apart.",
        "four_bit_repetition_ratio": "Repeated four-bit pattern frequency.",
        "unique_byte_ratio": "Fraction of distinct observed byte values.",
        "byte_entropy": "Empirical Shannon entropy of observed byte frequencies; not cryptographic entropy.",
        "sequence_length": "Number of bits in the sequence.",
    }

    rows = [
        {"Feature": name, "Description": descriptions.get(name, "Extracted sequence feature.")}
        for names in FEATURE_GROUPS.values()
        for name in names
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)

    with st.expander("View dataset records"):
        st.dataframe(
            df.drop(columns=["seed_metadata", "sequence_sha256"], errors="ignore"),
            use_container_width=True,
            hide_index=True,
        )
