
"""Extract statistical features from the BitScope dataset."""

import argparse
from pathlib import Path

import pandas as pd

from src.analysis.features import extract_features


def analyze_dataset(input_path: Path, output_path: Path) -> pd.DataFrame:
    data = pd.read_csv(input_path, dtype={"bit_sequence": str})

    required = {"sample_id", "label", "bit_sequence"}
    missing = required - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    rows = []

    for _, sample in data.iterrows():
        features = extract_features(sample["bit_sequence"])
        rows.append({
            "sample_id": sample["sample_id"],
            "label": sample["label"],
            **features,
        })

    result = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)

    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/raw/bit_sequences.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/features.csv"),
    )
    args = parser.parse_args()

    result = analyze_dataset(args.input, args.output)

    print(f"Analyzed {len(result)} samples")
    print(f"Saved features to {args.output}")
    print("\nFeature averages by class:")
    print(
        result.groupby("label")
        .mean(numeric_only=True)
        .round(4)
        .to_string()
    )


if __name__ == "__main__":
    main()
