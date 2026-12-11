
from src.crypto.rsa_demo import build_private_key, run_demo


def test_shared_prime_demo():
    result = run_demo()

    assert result["shared_prime_exists"] is True
    assert result["gcd_recovered_shared_prime"] is True
    assert result["first_key_factors_recovered"] is True
    assert result["second_key_factors_recovered"] is True
    assert result["first_private_key_decrypts"] is True
    assert result["second_private_key_decrypts"] is True


def test_private_key_construction():
    p = 1000000007
    q = 1000000009

    key = build_private_key(p, q)

    numbers = key.private_numbers()

    assert numbers.p == p
    assert numbers.q == q
    assert numbers.public_numbers.n == p * q
