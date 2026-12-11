
import streamlit as st

from dashboard.services.crypto_runner import run_ecdsa, run_rsa


RSA_RESULTS = {
    "shared_prime_exists": "Both test RSA keys were constructed with a shared prime.",
    "gcd_recovered_shared_prime": "The GCD operation recovered the shared prime.",
    "first_key_factors_recovered": "The first key's factors were recovered.",
    "second_key_factors_recovered": "The second key's factors were recovered.",
    "first_private_key_decrypts": "The first reconstructed private key decrypted its test message.",
    "second_private_key_decrypts": "The second reconstructed private key decrypted its test message.",
}

ECDSA_RESULTS = {
    "same_r": "The two signatures have the same r component.",
    "signatures_verified": "Both test signatures passed verification.",
    "nonce_recovered": "The deliberately reused nonce was recovered.",
    "private_key_recovered": "The test private key was recovered.",
    "recovered_public_key_matches": "The recovered private key produces the original public key.",
}


def render_results(results, descriptions):
    if not isinstance(results, dict):
        st.error("Unexpected result returned by the demonstration.")
        return

    st.markdown("### Demonstration results")

    for key, description in descriptions.items():
        if key not in results:
            st.warning(f"Missing expected result: {key}")
            continue

        passed = bool(results[key])

        if passed:
            st.success(f"PASS — {description}")
        else:
            st.error(f"FAIL — {description}")

    unexpected = set(results) - set(descriptions)

    if unexpected:
        st.caption(
            "Additional returned fields: " + ", ".join(sorted(unexpected))
        )


def render():
    st.title("Cryptographic Impact Lab")
    st.caption(
        "Controlled demonstrations of how defective randomness can "
        "undermine cryptographic operations."
    )

    st.warning(
        "These demonstrations use disposable local test keys and "
        "deliberately constructed failures. They do not inspect, recover, "
        "or attack real-world keys."
    )

    rsa_tab, ecdsa_tab = st.tabs([
        "RSA — Shared Prime",
        "ECDSA — Nonce Reuse",
    ])

    with rsa_tab:
        st.markdown("### RSA shared-prime demonstration")

        st.markdown(
            """
            RSA security depends on the difficulty of factoring the
            modulus into its prime components.

            If two independently generated RSA moduli accidentally share
            a prime factor, computing their greatest common divisor can
            expose that factor and allow reconstruction of the test keys.
            """
        )

        st.markdown(
            """
            <div class="section-card">
                <div class="section-kicker">Demonstration workflow</div>
                <p>1. Generate two disposable RSA test keys.</p>
                <p>2. Deliberately reuse one prime factor.</p>
                <p>3. Compute the GCD of the two moduli.</p>
                <p>4. Reconstruct the private keys and verify decryption.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("Run RSA demonstration", type="primary", key="run_rsa"):
            with st.spinner("Generating test keys and running demonstration..."):
                try:
                    st.session_state["rsa_results"] = run_rsa()
                    st.session_state["rsa_error"] = None
                except Exception as error:
                    st.session_state["rsa_results"] = None
                    st.session_state["rsa_error"] = str(error)

        if st.session_state.get("rsa_error"):
            st.error(st.session_state["rsa_error"])

        if st.session_state.get("rsa_results") is not None:
            render_results(
                st.session_state["rsa_results"],
                RSA_RESULTS,
            )

    with ecdsa_tab:
        st.markdown("### ECDSA nonce-reuse demonstration")

        st.markdown(
            """
            ECDSA signatures rely on a per-signature nonce.
            Reusing the same nonce across different messages can expose
            the private signing key through the signature relationships.

            This demonstration deliberately reuses a fixed nonce with
            two local test messages.
            """
        )

        st.markdown(
            """
            <div class="section-card">
                <div class="section-kicker">Demonstration workflow</div>
                <p>1. Generate a disposable ECDSA test key.</p>
                <p>2. Sign two different messages using the same nonce.</p>
                <p>3. Recover the reused nonce.</p>
                <p>4. Recover and verify the test private key.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            "Run ECDSA demonstration",
            type="primary",
            key="run_ecdsa",
        ):
            with st.spinner("Running ECDSA demonstration..."):
                try:
                    st.session_state["ecdsa_results"] = run_ecdsa()
                    st.session_state["ecdsa_error"] = None
                except Exception as error:
                    st.session_state["ecdsa_results"] = None
                    st.session_state["ecdsa_error"] = str(error)

        if st.session_state.get("ecdsa_error"):
            st.error(st.session_state["ecdsa_error"])

        if st.session_state.get("ecdsa_results") is not None:
            render_results(
                st.session_state["ecdsa_results"],
                ECDSA_RESULTS,
            )

    st.divider()

    st.markdown("### Cryptographic interpretation")

    st.markdown(
        """
        - RSA shared-prime reuse can compromise the affected test keys.
        - ECDSA nonce reuse can expose the affected test signing key.
        - These are deliberately constructed failure scenarios, not
          predictions made by the machine-learning models.
        - The demonstrations establish the consequences of specific
          cryptographic failures; they do not prove that a particular
          generator or real-world key is vulnerable.
        """
    )
