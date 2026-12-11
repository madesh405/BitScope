
"""Build a labelled dataset of controlled bit sequences."""

import argparse
import hashlib
from pathlib import Path

import pandas as pd

from src.generators.sources import GENERATORS


def make_sample(label: str, index: int, bits: int) -> dict:
    generator = GENERATORS[label]
    seed = 1000 + index

    if label == "secure_reference":
        sequence = generator(bits)
        config = "os_csprng"
        seed_metadata = "not_applicable"
    elif label == "weak_seed":
        sequence = generator(bits, seed=seed)
        config = "python_random"
        seed_metadata = str(seed)
    elif label == "biased":
        sequence = generator(bits, p_one=0.8, seed=seed)
        config = "p_one_0.8"
        seed_metadata = str(seed)
    elif label == "repeating":
        sequence = generator(bits, pattern="10110010")
        config = "pattern_10110010"
        seed_metadata = "not_applicable"
    elif label == "correlated":
        sequence = generator(bits, stay_probability=0.9, seed=seed)
        config = "stay_probability_0.9"
        seed_metadata = str(seed)
    elif label == "reduced_space":
        sequence = generator(bits, seed=seed, space_bits=4)
        config = "space_bits_4"
        seed_metadata = str(seed)
    else:
        raise ValueError(f"Unknown label: {label}")

    digest = hashlib.sha256(sequence.encode("ascii")).hexdigest()

    return {
        "sample_id": f"{label}_{index:05d}",
        "label": label,
        "generator_config": config,
        "seed_metadata": seed_metadata,
        "sequence_length": len(sequence),
        "sequence_sha256": digest,
        "bit_sequence": sequence,
    }


def build_dataset(samples_per_class: int, bits: int) -> pd.DataFrame:
    if samples_per_class <= 0 or bits <= 0:
        raise ValueError("samples_per_class and bits must be positive")

    rows = []
    for label in GENERATORS:
        for index in range(samples_per_class):
            rows.append(make_sample(label, index, bits))

    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples-per-class", type=int, default=100)
    parser.add_argument("--bits", type=int, default=4096)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/bit_sequences.csv"),
    )
    args = parser.parse_args()

    dataset = build_dataset(args.samples_per_class, args.bits)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(args.output, index=False)

    print(f"Saved {len(dataset)} samples to {args.output}")
    print(dataset["label"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
