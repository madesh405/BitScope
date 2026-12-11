
"""Controlled ECDSA nonce-reuse demonstration."""

import hashlib

from ecdsa import NIST256p, SigningKey, VerifyingKey, util


CURVE = NIST256p
ORDER = CURVE.order


def hash_message(message: str) -> int:
    digest = hashlib.sha256(message.encode()).digest()
    return int.from_bytes(digest, "big")


def sign_with_nonce(private_key: SigningKey, message: str, nonce: int):
    digest = hashlib.sha256(message.encode()).digest()

    return private_key.sign_digest(
        digest,
        sigencode=util.sigencode_string,
        k=nonce,
    )


def recover_nonce(z1: int, z2: int, s1: int, s2: int) -> int:
    denominator = (s1 - s2) % ORDER

    if denominator == 0:
        raise ValueError("Cannot recover nonce: denominator is zero")

    return ((z1 - z2) * pow(denominator, -1, ORDER)) % ORDER


def recover_private_key(r: int, s1: int, z1: int, nonce: int) -> int:
    return ((s1 * nonce - z1) * pow(r, -1, ORDER)) % ORDER


def run_demo():
    private_key = SigningKey.generate(curve=CURVE)
    public_key = private_key.verifying_key

    private_value = private_key.privkey.secret_multiplier
    nonce = 12345678901234567890

    messages = [
        "BitScope ECDSA test message one",
        "BitScope ECDSA test message two",
    ]

    signatures = [
        sign_with_nonce(private_key, message, nonce)
        for message in messages
    ]

    r1, s1 = util.sigdecode_string(signatures[0], ORDER)
    r2, s2 = util.sigdecode_string(signatures[1], ORDER)

    z1 = hash_message(messages[0])
    z2 = hash_message(messages[1])

    verified = [
        public_key.verify_digest(
            signature,
            hashlib.sha256(message.encode()).digest(),
            sigdecode=util.sigdecode_string,
        )
        for message, signature in zip(messages, signatures)
    ]

    recovered_nonce = recover_nonce(z1, z2, s1, s2)
    recovered_private = recover_private_key(r1, s1, z1, recovered_nonce)

    recovered_key = SigningKey.from_secret_exponent(
        recovered_private,
        curve=CURVE,
    )

    return {
        "same_r": r1 == r2,
        "signatures_verified": all(verified),
        "nonce_recovered": recovered_nonce == nonce,
        "private_key_recovered": recovered_private == private_value,
        "recovered_public_key_matches": (
            recovered_key.verifying_key.to_string()
            == public_key.to_string()
        ),
    }


if __name__ == "__main__":
    results = run_demo()

    print("========== ECDSA NONCE REUSE DEMO ==========")

    for name, result in results.items():
        print(f"{name}: {result}")
