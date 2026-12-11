
import pytest

from src.analysis.features import extract_features


def test_balanced_sequence():
    result = extract_features("01" * 50)
    assert result["ones_ratio"] == 0.5
    assert result["runs_count"] == 100


def test_biased_sequence():
    result = extract_features("1" * 80 + "0" * 20)
    assert result["ones_ratio"] == 0.8


def test_repeating_sequence():
    result = extract_features("10110010" * 10)
    assert result["sequence_length"] == 80
    assert result["longest_run"] == 2


def test_correlated_sequence():
    result = extract_features("0" * 50 + "1" * 50)
    assert result["lag1_correlation"] > 0


def test_invalid_sequence():
    with pytest.raises(ValueError):
        extract_features("0102")


def test_empty_sequence():
    with pytest.raises(ValueError):
        extract_features("")


def test_invalid_block_size():
    with pytest.raises(ValueError):
        extract_features("0101", block_size=0)



from src.generators.sources import generate_correlated, generate_reduced_space, generate_repeating


def test_correlated_generator_has_high_lag1_correlation():
    bits = generate_correlated(4096, stay_probability=0.9, seed=42)
    result = extract_features(bits)
    assert result["lag1_correlation"] > 0.6


def test_reduced_space_has_lag4_structure():
    bits = generate_reduced_space(4096, seed=42, space_bits=4)
    result = extract_features(bits)
    assert result["lag4_correlation"] > 0.3
    assert result["four_bit_repetition_ratio"] > 0.4


def test_repeating_generator_has_lag8_correlation():
    bits = generate_repeating(4096, pattern="10110010")
    result = extract_features(bits)
    assert result["lag8_correlation"] > 0.99


def test_lag3_correlation_detects_three_bit_structure():
    from src.generators.sources import generate_reduced_space

    bits = generate_reduced_space(4096, seed=42, space_bits=3)
    result = extract_features(bits)
    assert result["lag3_correlation"] > 0.3


def test_reduced_space_has_limited_unique_bytes():
    bits = generate_reduced_space(4096, seed=42, space_bits=3)
    result = extract_features(bits)
    assert result["unique_byte_ratio"] <= 8 / 256


def test_byte_entropy_is_bounded():
    result = extract_features("01" * 512)
    assert 0 <= result["byte_entropy"] <= 8
