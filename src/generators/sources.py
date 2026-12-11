"""Controlled bit-sequence generators for BitScope experiments."""

import secrets
import random


def _check_length(n: int) -> None:
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")


def generate_secure(n: int) -> str:
    """Generate n reference bits using the operating system CSPRNG."""
    _check_length(n)
    out = []
    remaining = n
    while remaining:
        width = min(remaining, 256)
        out.append(format(secrets.randbits(width), f"0{width}b"))
        remaining -= width
    return "".join(out)


def generate_weak_seed(n: int, seed: int = 7) -> str:
    """Generate a reproducible sequence with Python's non-cryptographic PRNG."""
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
    """Generate a Markov-like sequence that tends to retain its previous bit."""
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


def generate_reduced_space(n: int, seed: int = 7, space_bits: int = 8) -> str:
    """Repeat draws from a small set of fixed-width values.

    This intentionally models a restricted output space; it is not a
    cryptographic generator.
    """
    _check_length(n)
    if not isinstance(space_bits, int) or not 1 <= space_bits <= 16:
        raise ValueError("space_bits must be an integer from 1 to 16")
    rng = random.Random(seed)
    chunks = []
    remaining = n
    while remaining:
        width = min(space_bits, remaining)
        value = rng.randrange(1 << space_bits)
        chunks.append(format(value, f"0{space_bits}b")[:width])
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
