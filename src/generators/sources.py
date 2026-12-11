
"""Controlled bit-sequence generators for BitScope experiments."""

import secrets
import random


def _check_length(n: int) -> None:
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")


def generate_secure(n: int) -> str:
    """Generate reference bits using the operating system CSPRNG."""
    _check_length(n)
    out = []
    remaining = n
    while remaining:
        width = min(remaining, 256)
        out.append(format(secrets.randbits(width), f"0{width}b"))
        remaining -= width
    return "".join(out)


def generate_weak_seed(n: int, seed: int = 7) -> str:
    """Generate a reproducible sequence using a non-cryptographic PRNG."""
    _check_length(n)
    rng = random.Random(seed)
    return "".join(str(rng.getrandbits(1)) for _ in range(n))


def generate_biased(n: int, p_one: float = 0.8, seed: int = 7) -> str:
    """Generate bits with a controllable probability of one."""
    _check_length(n)
    if not 0.0 <= p_one <= 1.0:
        raise ValueError("p_one must be between 0 and 1")
    rng = random.Random(seed)
    return "".join("1" if rng.random() < p_one else "0" for _ in range(n))


def generate_repeating(n: int, pattern: str = "10110010") -> str:
    """Repeat a fixed pattern until n bits have been produced."""
    _check_length(n)
    if not pattern or any(bit not in "01" for bit in pattern):
        raise ValueError("pattern must be a non-empty binary string")
    return (pattern * ((n + len(pattern) - 1) // len(pattern)))[:n]


def generate_correlated(
    n: int, stay_probability: float = 0.9, seed: int = 7
) -> str:
    """Generate bits that tend to retain their previous value."""
    _check_length(n)
    if not 0.0 <= stay_probability <= 1.0:
        raise ValueError("stay_probability must be between 0 and 1")
    rng = random.Random(seed)
    current = rng.choice("01")
    bits = [current]
    for _ in range(n - 1):
        if rng.random() > stay_probability:
            current = "1" if current == "0" else "0"
        bits.append(current)
    return "".join(bits)


def generate_reduced_space(n: int, seed: int = 7, space_bits: int = 4) -> str:
    """Generate 8-bit symbols from a restricted 2**space_bits alphabet.

    Each symbol repeats its randomly generated bits to fill 8 output bits.
    For example, space_bits=4 maps 4 random bits to 8 output bits by
    repeating the 4-bit pattern. This deliberately introduces structure.
    """
    _check_length(n)
    if space_bits not in (1, 2, 4, 8):
        raise ValueError("space_bits must be one of 1, 2, 4 or 8")

    rng = random.Random(seed)
    repeat_count = 8 // space_bits
    chunks = []
    remaining = n

    while remaining:
        value = rng.getrandbits(space_bits)
        symbol = format(value, f"0{space_bits}b") * repeat_count
        width = min(8, remaining)
        chunks.append(symbol[:width])
        remaining -= width

    return "".join(chunks)


GENERATORS = {
    "secure_reference": generate_secure,
    "weak_seed": generate_weak_seed,
    "biased": generate_biased,
    "repeating": generate_repeating,
    "correlated": generate_correlated,
    "reduced_space": generate_reduced_space,
}
