
"""Controlled RSA shared-prime demonstration."""

from math import gcd

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes


PUBLIC_EXPONENT = 65537


def generate_test_key():
    return rsa.generate_private_key(
        public_exponent=PUBLIC_EXPONENT,
        key_size=1024,
    )


def build_private_key(p, q, e=PUBLIC_EXPONENT):
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)

    public_numbers = rsa.RSAPublicNumbers(e, p * q)

    private_numbers = rsa.RSAPrivateNumbers(
        p=p,
        q=q,
        d=d,
        dmp1=d % (p - 1),
        dmq1=d % (q - 1),
        iqmp=pow(q, -1, p),
        public_numbers=public_numbers,
    )

    return private_numbers.private_key()


def run_demo():
    original_key1 = generate_test_key()
    original_key2 = generate_test_key()

    numbers1 = original_key1.private_numbers()
    numbers2 = original_key2.private_numbers()

    p = numbers1.p
    q1 = numbers1.q
    q2 = numbers2.q

    while q2 in (p, q1):
        original_key2 = generate_test_key()
        numbers2 = original_key2.private_numbers()
        q2 = numbers2.q

    n1 = p * q1
    n2 = p * q2

    recovered_factor = gcd(n1, n2)

    recovered_q1 = n1 // recovered_factor
    recovered_q2 = n2 // recovered_factor

    recovered_key1 = build_private_key(recovered_factor, recovered_q1)
    recovered_key2 = build_private_key(recovered_factor, recovered_q2)

    message1 = b"BitScope RSA test message one"
    message2 = b"BitScope RSA test message two"

    ciphertext1 = recovered_key1.public_key().encrypt(
        message1,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    ciphertext2 = recovered_key2.public_key().encrypt(
        message2,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    decrypted1 = recovered_key1.decrypt(
        ciphertext1,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    decrypted2 = recovered_key2.decrypt(
        ciphertext2,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    return {
        "shared_prime_exists": p == numbers1.p == recovered_factor,
        "gcd_recovered_shared_prime": recovered_factor == p,
        "first_key_factors_recovered": (
            recovered_factor == numbers1.p
            and recovered_q1 == numbers1.q
        ),
        "second_key_factors_recovered": (
    	    recovered_factor == p
    	    and recovered_q2 == q2
	),
        "first_private_key_decrypts": decrypted1 == message1,
        "second_private_key_decrypts": decrypted2 == message2,
    }


if __name__ == "__main__":
    results = run_demo()

    print("========== RSA SHARED-PRIME DEMO ==========")

    for name, result in results.items():
        print(f"{name}: {result}")
