
import pytest

from src.generators.sources import (
    generate_biased,
    generate_correlated,
    generate_reduced_space,
    generate_repeating,
    generate_secure,
    generate_weak_seed,
)


def test_all_generators_return_binary_strings():
    generators = [
        generate_secure(128),
        generate_weak_seed(128),
        generate_biased(128),
        generate_repeating(128),
        generate_correlated(128),
        generate_reduced_space(128),
    ]
    assert all(len(bits) == 128 and set(bits) <= {"0", "1"} for bits in generators)


def test_seeded_generators_are_reproducible():
    assert generate_weak_seed(128, seed=12) == generate_weak_seed(128, seed=12)
    assert generate_biased(128, seed=12) == generate_biased(128, seed=12)
    assert generate_correlated(128, seed=12) == generate_correlated(128, seed=12)
    assert generate_reduced_space(128, seed=12) == generate_reduced_space(128, seed=12)


def test_repeating_generator_repeats_pattern():
    assert generate_repeating(16, "10") == "10" * 8


def test_reduced_space_repeats_four_bit_symbols():
    bits = generate_reduced_space(128, seed=12, space_bits=4)
    symbols = [bits[i:i + 8] for i in range(0, len(bits), 8)]
    assert all(symbol[:4] == symbol[4:] for symbol in symbols)


@pytest.mark.parametrize("n", [0, -1])
def test_generators_reject_invalid_length(n):
    with pytest.raises(ValueError):
        generate_weak_seed(n)


def test_biased_generator_rejects_invalid_probability():
    with pytest.raises(ValueError):
        generate_biased(10, p_one=1.5)


def test_repeating_generator_rejects_invalid_pattern():
    with pytest.raises(ValueError):
        generate_repeating(10, pattern="102")


def test_reduced_space_three_bit_structure():
    bits = generate_reduced_space(128, seed=12, space_bits=3)
    symbols = [bits[i:i + 8] for i in range(0, len(bits), 8)]
    assert all(symbol[:3] == symbol[3:6] for symbol in symbols)
    assert all(symbol[:2] == symbol[6:8] for symbol in symbols)


def test_reduced_space_three_bit_length():
    bits = generate_reduced_space(103, seed=12, space_bits=3)
    assert len(bits) == 103
    assert set(bits) <= {"0", "1"}


def test_reduced_space_three_bit_reproducibility():
    first = generate_reduced_space(128, seed=42, space_bits=3)
    second = generate_reduced_space(128, seed=42, space_bits=3)
    assert first == second
