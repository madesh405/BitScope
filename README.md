# BitScope

**A Learning-Assisted Laboratory for Detecting Randomness Failures and Studying Their Cryptographic Impact**

BitScope is an educational and experimental project that investigates how defective random-number generation can be identified through statistical analysis and machine learning, and why randomness failures matter to cryptographic systems.

The project combines controlled randomness generation, statistical feature extraction, supervised and unsupervised learning, and isolated cryptographic demonstrations.

## Research Objectives

- Generate controlled reference and defective bit sequences.
- Extract statistical features that describe randomness patterns.
- Train machine-learning models to identify suspicious sequences.
- Evaluate model performance on unseen generator configurations.
- Demonstrate selected cryptographic failure modes using disposable test keys.
- Study model limitations, false positives and detection boundaries.

## Architecture

BitScope is organized into four main experimental stages:

1. **Randomness generation:** Create secure reference sequences and controlled defective sequences.
2. **Statistical analysis:** Extract numerical features describing bias, repetition, correlation and byte-level distributions.
3. **Machine-learning detection:** Use supervised and unsupervised models to identify suspicious patterns.
4. **Cryptographic demonstrations:** Reproduce selected ECDSA and RSA failure scenarios using local test keys.

## Randomness Generators

The project currently supports six generator categories:

| Generator | Purpose |
|---|---|
| Secure reference | Uses Python's `secrets` module |
| Weak seed | Reproducible sequences using Python's seeded PRNG |
| Biased | Produces sequences with an increased probability of 1s |
| Repeating | Generates periodic bit patterns |
| Correlated | Introduces dependence between consecutive bits |
| Reduced space | Generates byte patterns from a restricted symbol space |

The dataset contains 600 samples, with 100 samples per generator category. Each sequence contains 4,096 bits.

Training and testing configurations are separated to investigate generalization beyond the exact configurations used during training.

## Statistical Feature Extraction

The feature extraction engine currently calculates 17 numerical features:

- Sequence length
- Ones and zeros ratios
- Monobit statistic
- Runs count
- Transition ratio
- Lag correlations (1, 2, 3, 4 and 8)
- Block-frequency variance
- Repeated-pair ratio
- Longest run
- Four-bit repetition ratio
- Unique-byte ratio
- Byte entropy

These features describe observable statistical patterns. They are not direct measurements of cryptographic unpredictability.

## Machine-Learning Models

### Random Forest

A supervised Random Forest classifier is trained to classify the six generator categories.

Current experiment:

| Metric | Result |
|---|---:|
| Accuracy | 78.15% |
| Balanced accuracy | 80.33% |
| Macro F1-score | 80.33% |

The classifier identifies the deliberately constructed biased, correlated, repeating and reduced-space test configurations effectively.

However, distinguishing weak-seed sequences from secure reference sequences remains difficult.

### Isolation Forest

An unsupervised Isolation Forest is trained using only secure-reference training samples and evaluated against the test dataset.

| Metric | Result |
|---|---:|
| Accuracy | 81.11% |
| F1-score | 87.59% |
| Balanced accuracy | 79.91% |

The model detects all test samples from the deliberately constructed biased, correlated, repeating and reduced-space categories in the current experiment.

It also flags some secure-reference and weak-seed samples, demonstrating that anomaly detection can produce false positives.

### Feature Importance

The most influential features in the current Random Forest experiment include:

1. Unique-byte ratio
2. Four-bit repetition ratio
3. Byte entropy
4. Block-frequency variance
5. Monobit statistic
6. Longest run
7. Lag-4 correlation

Adding byte-level features improved the Random Forest accuracy from 70.00% to 78.15% compared with the preceding 14-feature experiment.

## Cryptographic Impact Demonstrations

These experiments are separate, controlled demonstrations. They illustrate specific cryptographic failure mechanisms rather than claiming that the ML classifier predicts private-key compromise.

### 1. ECDSA Nonce Reuse

Location: `src/crypto/ecdsa_demo.py`

ECDSA signatures depend on a per-signature nonce. Reusing the same nonce for two different messages can expose the signing private key.

The demonstration:

- Generates a disposable ECDSA key.
- Signs two different messages using the same nonce.
- Verifies both signatures.
- Recovers the reused nonce mathematically.
- Recovers the private key.
- Checks that the recovered public key matches the original.

### 2. RSA Shared-Prime Detection

Location: `src/crypto/rsa_demo.py`

RSA security relies on the difficulty of factoring the public modulus. If two RSA moduli share a prime factor, a GCD calculation can reveal that factor.

The demonstration:

- Generates disposable RSA test material.
- Constructs two RSA moduli that deliberately share a prime.
- Calculates their greatest common divisor.
- Recovers both moduli's prime factors.
- Reconstructs the corresponding private keys.
- Verifies the reconstructed keys through encryption and decryption.

**Both demonstrations use local test keys only. They are not intended for production cryptography or third-party key analysis.**

## Installation

Requirements: Python 3.12 recommended.

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

## Running the Project

### Generate the dataset

```powershell
python -m src.dataset_builder --samples-per-class 100 --bits 4096 --output data/raw/bit_sequences.csv
```

### Extract statistical features

```powershell
python -m src.analysis.analyze_dataset
```

### Train machine-learning models

```powershell
python -m src.analysis.train_models
```

### Run the ECDSA demonstration

```powershell
python -m src.crypto.ecdsa_demo
```

### Run the RSA demonstration

```powershell
python -m src.crypto.rsa_demo
```

### Run the complete test suite

```powershell
python -m pytest -v
```

The current implementation passes **30 automated tests**.

## Repository Structure

```text
BitScope/
├── data/
│   ├── raw/
│   └── processed/
├── src/
│   ├── generators/
│   │   └── sources.py
│   ├── analysis/
│   │   ├── features.py
│   │   ├── analyze_dataset.py
│   │   └── train_models.py
│   ├── crypto/
│   │   ├── ecdsa_demo.py
│   │   └── rsa_demo.py
│   └── dataset_builder.py
├── tests/
│   ├── test_generators.py
│   ├── test_dataset_builder.py
│   ├── test_features.py
│   ├── test_ecdsa_demo.py
│   └── test_rsa_demo.py
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## Research Limitations

- Statistical randomness does not establish cryptographic unpredictability.
- Machine-learning predictions depend on the generators, configurations and features represented in the dataset.
- The reduced-space generator is a deliberately constructed structural defect, not a model of every possible weak random-number generator.
- Weak-seed and secure-reference sequences can be statistically difficult to distinguish.
- Anomaly detection may flag legitimate reference sequences.
- Cryptographic demonstrations reproduce specific failure scenarios; they do not prove that a statistical classifier can predict private-key compromise.
- The experiments use synthetic data and disposable keys. They do not assess production secrets or third-party systems.

## Future Work

- Expand the range of controlled randomness defects.
- Evaluate additional statistical features and machine-learning approaches.
- Improve generalization testing across unseen configurations.
- Develop explainable experiment reports.
- Build an interactive dashboard for exploring results.

## License

MIT License. See [LICENSE](LICENSE).
