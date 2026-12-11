
"""Statistical feature extraction for BitScope."""

import numpy as np


def calculate_lag_correlation(x, lag):
    if len(x) <= lag:
        return 0.0

    a = x[:-lag].astype(np.float64)
    b = x[lag:].astype(np.float64)

    if np.std(a) == 0 or np.std(b) == 0:
        return 0.0

    return float(np.corrcoef(a, b)[0, 1])


def extract_features(bits: str, block_size: int = 128) -> dict:
    if not bits or any(bit not in "01" for bit in bits):
        raise ValueError("bits must be a non-empty binary string")

    if block_size <= 0:
        raise ValueError("block_size must be positive")

    x = np.fromiter((int(b) for b in bits), dtype=np.int8)
    n = len(x)

    ones = int(x.sum())
    zeros = n - ones
    ones_ratio = ones / n

    runs = 1 + int(np.count_nonzero(x[1:] != x[:-1]))
    transitions = runs - 1

    longest_run = 1
    current_run = 1

    for i in range(1, n):
        if x[i] == x[i - 1]:
            current_run += 1
            longest_run = max(longest_run, current_run)
        else:
            current_run = 1

    centered = x.astype(np.float64) - ones_ratio
    denominator = float(np.dot(centered, centered))

    if n > 1 and denominator > 0:
        lag1_correlation = float(
            np.dot(centered[:-1], centered[1:]) / denominator
        )
    else:
        lag1_correlation = 0.0

    usable = (n // block_size) * block_size

    if usable:
        blocks = x[:usable].reshape(-1, block_size)
        block_ratios = blocks.mean(axis=1)
        block_frequency_variance = float(np.var(block_ratios))
    else:
        block_frequency_variance = 0.0

    pairs = [bits[i:i + 2] for i in range(n - 1)]
    repeated_pair_ratio = (
        sum(pairs[i] == pairs[i - 1] for i in range(1, len(pairs)))
        / (len(pairs) - 1)
        if len(pairs) > 1 else 0.0
    )

    lag2_correlation = calculate_lag_correlation(x, 2)
    lag3_correlation = calculate_lag_correlation(x, 3)
    lag4_correlation = calculate_lag_correlation(x, 4)
    lag8_correlation = calculate_lag_correlation(x, 8)

    four_bit_patterns = [
        bits[i:i + 4] for i in range(0, n - 3, 4)
    ]

    four_bit_repetition_ratio = (
        sum(
            four_bit_patterns[i] == four_bit_patterns[i - 1]
            for i in range(1, len(four_bit_patterns))
        ) / (len(four_bit_patterns) - 1)
        if len(four_bit_patterns) > 1 else 0.0
    )

    byte_count = n // 8
    byte_values = [
        int(bits[i:i + 8], 2)
        for i in range(0, byte_count * 8, 8)
    ]

    if byte_count:
        byte_frequencies = np.bincount(byte_values, minlength=256)
        probabilities = byte_frequencies[byte_frequencies > 0] / byte_count
        unique_byte_ratio = len(probabilities) / 256
        byte_entropy = float(
            -np.sum(probabilities * np.log2(probabilities))
        )
    else:
        unique_byte_ratio = 0.0
        byte_entropy = 0.0

    return {
        "sequence_length": n,
        "ones_ratio": ones_ratio,
        "zeros_ratio": zeros / n,
        "monobit_statistic": abs(ones - zeros) / np.sqrt(n),
        "runs_count": runs,
        "transition_ratio": transitions / max(n - 1, 1),
        "lag1_correlation": lag1_correlation,
        "block_frequency_variance": block_frequency_variance,
        "repeated_pair_ratio": repeated_pair_ratio,
        "longest_run": longest_run,
        "lag2_correlation": lag2_correlation,
        "lag3_correlation": lag3_correlation,
        "lag4_correlation": lag4_correlation,
        "lag8_correlation": lag8_correlation,
        "four_bit_repetition_ratio": four_bit_repetition_ratio,
        "unique_byte_ratio": unique_byte_ratio,
        "byte_entropy": byte_entropy,
    }
