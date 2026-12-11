
from src.crypto.ecdsa_demo import (
    ORDER,
    recover_nonce,
    recover_private_key,
    run_demo,
)


def test_nonce_reuse_demo():
    result = run_demo()

    assert result["same_r"] is True
    assert result["signatures_verified"] is True
    assert result["nonce_recovered"] is True
    assert result["private_key_recovered"] is True
    assert result["recovered_public_key_matches"] is True


def test_nonce_recovery_rejects_zero_denominator():
    try:
        recover_nonce(100, 200, 50, 50)
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_private_key_recovery():
    private_key = 123456789
    nonce = 987654321
    z = 12345
    r = 54321

    s = ((z + r * private_key) * pow(nonce, -1, ORDER)) % ORDER

    recovered = recover_private_key(r, s, z, nonce)

    assert recovered == private_key
