
"""Build a configuration-aware labelled dataset for BitScope experiments."""

import argparse
import hashlib
from pathlib import Path
import random

import pandas as pd

from src.generators.sources import GENERATORS


CONFIGURATIONS = {
    "secure_reference": [
        {"id": "secure_train", "split": "train", "params": {}},
        {"id": "secure_test", "split": "test", "params": {}},
    ],
    "weak_seed": [
        {"id": "weak_seed_range_A", "split": "train", "params": {}},
        {"id": "weak_seed_range_B", "split": "test", "params": {}},
    ],
    "biased": [
        {"id": "biased_065", "split": "train", "params": {"p_one": 0.65}},
        {"id": "biased_075", "split": "train", "params": {"p_one": 0.75}},
        {"id": "biased_090", "split": "train", "params": {"p_one": 0.90}},
        {"id": "biased_070", "split": "test", "params": {"p_one": 0.70}},
        {"id": "biased_085", "split": "test", "params": {"p_one": 0.85}},
    ],
    "correlated": [
        {"id": "correlated_065", "split": "train", "params": {"stay_probability": 0.65}},
        {"id": "correlated_075", "split": "train", "params": {"stay_probability": 0.75}},
        {"id": "correlated_090", "split": "train", "params": {"stay_probability": 0.90}},
        {"id": "correlated_070", "split": "test", "params": {"stay_probability": 0.70}},
        {"id": "correlated_085", "split": "test", "params": {"stay_probability": 0.85}},
    ],
    "repeating": [
        {"id": "period_5", "split": "train", "params": {"period": 5}},
        {"id": "period_7", "split": "train", "params": {"period": 7}},
        {"id": "period_9", "split": "train", "params": {"period": 9}},
        {"id": "period_6", "split": "test", "params": {"period": 6}},
        {"id": "period_10", "split": "test", "params": {"period": 10}},
    ],
    "reduced_space": [
        {"id": "space_1", "split": "train", "params": {"space_bits": 1}},
        {"id": "space_4", "split": "train", "params": {"space_bits": 4}},
        {"id": "space_2", "split": "test", "params": {"space_bits": 2}},
        {"id": "space_3", "split": "test", "params": {"space_bits": 3}},
    ],
}

def make_periodic_pattern(period: int, seed: int, used_patterns: set) -> str:
    rng = random.Random(seed)

    while True:
        pattern = format(rng.getrandbits(period), f"0{period}b")
        if pattern in used_patterns:
            continue

        is_fundamental = all(
            pattern != pattern[:d] * (period // d)
            for d in range(1, period)
            if period % d == 0
        )

        if is_fundamental:
            used_patterns.add(pattern)
            return pattern
        
        
def make_sample(label: str, index: int, bits: int, config: dict, used_patterns=None) -> dict:
    generator = GENERATORS[label]
    params = config["params"]
    split = config["split"]

    if split == "train":
        seed = 1000 + index
    else:
        seed = 900000000 + index

    if label == "secure_reference":
        sequence = generator(bits)
        generator_config = "os_csprng"
        seed_metadata = "not_applicable"

    elif label == "weak_seed":
        sequence = generator(bits, seed=seed)
        generator_config = "python_random"
        seed_metadata = str(seed)

    elif label == "biased":
        p_one = params["p_one"]
        sequence = generator(bits, p_one=p_one, seed=seed)
        generator_config = f"p_one_{p_one}"
        seed_metadata = str(seed)

    elif label == "correlated":
        probability = params["stay_probability"]
        sequence = generator(bits, stay_probability=probability, seed=seed)
        generator_config = f"stay_probability_{probability}"
        seed_metadata = str(seed)

    elif label == "repeating":
        period = params["period"]
        pattern = make_periodic_pattern(period, seed, used_patterns[config["id"]])
        sequence = generator(bits, pattern=pattern)
        generator_config = f"period_{period}"
        seed_metadata = str(seed)

    elif label == "reduced_space":
        space_bits = params["space_bits"]
        sequence = generator(bits, seed=seed, space_bits=space_bits)
        generator_config = f"space_bits_{space_bits}"
        seed_metadata = str(seed)

    else:
        raise ValueError(f"Unknown label: {label}")

    digest = hashlib.sha256(sequence.encode("ascii")).hexdigest()

    return {
        "sample_id": f"{label}_{index:05d}",
        "label": label,
        "split": split,
        "config_id": config["id"],
        "generator_config": generator_config,
        "seed_metadata": seed_metadata,
        "sequence_length": len(sequence),
        "sequence_sha256": digest,
        "bit_sequence": sequence,
    }


def build_dataset(samples_per_class: int, bits: int) -> pd.DataFrame:
    if samples_per_class <= 0 or bits <= 0:
        raise ValueError("samples_per_class and bits must be positive")

    rows = []

    used_patterns = {config["id"]: set() for configs in CONFIGURATIONS.values() for config in configs}
    
    for label, configurations in CONFIGURATIONS.items():
        for index in range(samples_per_class):
            config = configurations[index % len(configurations)]
            rows.append(make_sample(label, index, bits, config, used_patterns))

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
    print("\nSamples per class:")
    print(dataset["label"].value_counts().sort_index().to_string())

    print("\nSamples by split:")
    print(dataset.groupby(["label", "split"]).size().to_string())

    print("\nConfiguration distribution:")
    print(dataset.groupby(["label", "config_id"]).size().to_string())


if __name__ == "__main__":
    main()
