
<div align="center">

# BitScope

### A Learning-Assisted Laboratory for Detecting Randomness Failures and Studying Their Cryptographic Impact

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://www.python.org/)
[![Machine Learning](https://img.shields.io/badge/ML-scikit--learn-orange)](https://scikit-learn.org/)
[![Tests](https://img.shields.io/badge/Tests-33%20Passing-brightgreen)](#testing)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Randomness Analysis | Machine Learning | Cryptographic Experiments**

</div>

---

## Overview

BitScope is an experimental cryptography project that investigates how defective random-number generation can be identified through statistical analysis and machine learning, and why randomness failures matter to cryptographic systems.

The project combines controlled randomness generation, statistical feature extraction, supervised and unsupervised learning, and isolated cryptographic demonstrations.

### Project Highlights

| Component | Current implementation |
|---|---:|
| Dataset samples | 600 |
| Generator categories | 6 |
| Statistical features | 17 |
| Random Forest accuracy | 78.15% |
| Isolation Forest accuracy | 81.11% |
| Automated tests | 33 passing |
| Cryptographic demonstrations | ECDSA + RSA |

---

## 1. Experimental Pipeline

BitScope follows four main experimental stages:

```mermaid
flowchart TD
    A["Controlled Randomness Generators"] --> B["Dataset Builder"]
    B --> C["Statistical Feature Extraction"]
    C --> D["Machine Learning"]
    D --> E["Random Forest"]
    D --> F["Isolation Forest"]
    E --> G["Model Evaluation"]
    F --> G
    G --> H["Reports and Visualizations"]
    I["Disposable Test Keys"] --> J["ECDSA Nonce Reuse"]
    I --> K["RSA Shared Prime Detection"]
```

The ML experiments and cryptographic demonstrations are separate experiments. The classifier does not predict whether a private key has been compromised.

---

## 2. Dataset and Randomness Generators

BitScope currently supports six generator categories.

| Generator | Description |
|---|---|
| Secure Reference | Uses Python's `secrets` module |
| Weak Seed | Reproducible sequences using a seeded PRNG |
| Biased | Generates sequences with an increased probability of 1s |
| Repeating | Produces periodic bit patterns |
| Correlated | Introduces dependence between consecutive bits |
| Reduced Space | Generates byte patterns from a restricted symbol space |

**Dataset configuration:**
- 600 total samples.
- 100 samples per generator category.
- 4,096 bits per sample.
- Training and testing configurations separated to evaluate generalization.

### Dataset Distribution

![Dataset Distribution](reports/dataset_distribution.png)

---

## 3. Statistical Feature Extraction

The feature extraction engine calculates 17 numerical features.

| Feature Group | Extracted Features |
|---|---|
| Bit distribution | Ones ratio, zeros ratio, monobit statistic |
| Bit transitions | Runs count, transition ratio |
| Correlation | Lag-1, lag-2, lag-3, lag-4, lag-8 |
| Repetition | Repeated-pair ratio, four-bit repetition ratio |
| Sequence structure | Longest run, sequence length |
| Block analysis | Block-frequency variance |
| Byte analysis | Unique-byte ratio, byte entropy |

These features describe observable statistical patterns. They are not direct measurements of cryptographic unpredictability.

---

## 4. Machine Learning Experiments

### A. Random Forest — Supervised Classification

The Random Forest classifier identifies the six generator categories.

| Evaluation Metric | Result |
|---|---:|
| Accuracy | **78.15%** |
| Balanced Accuracy | **80.33%** |
| Macro F1-score | **80.33%** |

#### Confusion Matrix

![Random Forest Confusion Matrix](reports/random_forest_confusion_matrix.png)

The classifier identifies the deliberately constructed biased, correlated, repeating, and reduced-space configurations effectively.

However, distinguishing weak-seed sequences from secure-reference sequences remains difficult.

### B. Isolation Forest — Anomaly Detection

The Isolation Forest is trained using only secure-reference training samples and evaluated against the test dataset.

| Evaluation Metric | Result |
|---|---:|
| Accuracy | **81.11%** |
| Balanced Accuracy | **79.91%** |
| F1-score | **87.59%** |

#### Confusion Matrix

![Isolation Forest Confusion Matrix](reports/isolation_forest_confusion_matrix.png)

#### Detection by Generator

| Generator | Detection Rate |
|---|---:|
| Biased | 100% |
| Correlated | 100% |
| Reduced Space | 100% |
| Repeating | 100% |
| Secure Reference | 22% flagged |
| Weak Seed | 20% flagged |

The detector also flags some secure-reference samples, demonstrating the possibility of false positives.

### C. Feature Importance

The Random Forest feature-importance analysis identifies which features contributed most to its predictions.

![Feature Importance](reports/feature_importance.png)

Top features:

| Rank | Feature | Importance |
|---:|---|---:|
| 1 | Unique Byte Ratio | 0.130339 |
| 2 | Four-bit Repetition Ratio | 0.101025 |
| 3 | Byte Entropy | 0.100073 |
| 4 | Block Frequency Variance | 0.088431 |
| 5 | Monobit Statistic | 0.078848 |
| 6 | Longest Run | 0.078134 |
| 7 | Lag-4 Correlation | 0.075863 |

Adding byte-level features improved Random Forest accuracy from 70.00% to 78.15% compared with the preceding 14-feature experiment.

---

## 5. Cryptographic Impact Demonstrations

These experiments demonstrate specific cryptographic failure mechanisms using disposable local test keys.

### A. ECDSA Nonce Reuse

**File:** `src/crypto/ecdsa_demo.py`

ECDSA signatures depend on a per-signature nonce. Reusing the same nonce for different messages can expose the signing private key.

The demonstration:
- Generates a disposable ECDSA key.
- Signs two different messages using the same nonce.
- Verifies both signatures.
- Recovers the reused nonce mathematically.
- Recovers the private key.
- Verifies that the recovered public key matches the original.

### B. RSA Shared-Prime Detection

**File:** `src/crypto/rsa_demo.py`

If two RSA moduli share a prime factor, a greatest common divisor calculation can reveal that factor.

The demonstration:
- Generates disposable RSA test material.
- Constructs two RSA moduli that deliberately share a prime.
- Calculates their GCD.
- Recovers both moduli's prime factors.
- Reconstructs the private keys.
- Verifies the reconstructed keys through encryption and decryption.

**Both demonstrations use local test keys only. They are not intended for production cryptography or third-party key analysis.**

---

## 6. Experiment Reporting

BitScope includes an automated reporting module.

**Generate the reports:**

```powershell
python -m src.reporting.generate_report
```

The reporting module generates:

| Output | Description |
|---|---|
| `dataset_distribution.png` | Dataset distribution |
| `random_forest_confusion_matrix.png` | Random Forest evaluation |
| `isolation_forest_confusion_matrix.png` | Isolation Forest evaluation |
| `feature_importance.png` | Feature importance |
| `metrics.json` | Machine-readable experiment metrics |
| `experiment_report.md` | Complete Markdown report |

All generated outputs are stored in `reports/`.

---

## 7. Installation

**Recommended Python version:** 3.12

Clone the repository:

```powershell
git clone https://github.com/madesh405/BitScope.git
cd BitScope
```

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks environment activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

---

## 8. Running the Project

Run commands from the repository root.

### Step 1 — Generate Dataset

```powershell
python -m src.dataset_builder --samples-per-class 100 --bits 4096 --output data/raw/bit_sequences.csv
```

### Step 2 — Extract Features

```powershell
python -m src.analysis.analyze_dataset
```

### Step 3 — Train Models

```powershell
python -m src.analysis.train_models
```

### Step 4 — Generate Reports

```powershell
python -m src.reporting.generate_report
```

### Step 5 — Run Cryptographic Demonstrations

```powershell
python -m src.crypto.ecdsa_demo
python -m src.crypto.rsa_demo
```

### Testing

```powershell
python -m pytest -v
```

**Current test result: 33 passed.**

---

## 9. Repository Structure

```text
BitScope/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── reports/
│   ├── dataset_distribution.png
│   ├── random_forest_confusion_matrix.png
│   ├── isolation_forest_confusion_matrix.png
│   ├── feature_importance.png
│   ├── metrics.json
│   └── experiment_report.md
│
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
│   ├── reporting/
│   │   └── generate_report.py
│   └── dataset_builder.py
│
├── tests/
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

---

## 10. Research Limitations

- Statistical randomness does not establish cryptographic unpredictability.
- ML performance depends on the generators, configurations, features, and sample sizes represented in the dataset.
- The reduced-space generator is a deliberately constructed structural defect, not a model of every possible weak random-number generator.
- Weak-seed and secure-reference sequences can be statistically difficult to distinguish.
- Anomaly detection can flag legitimate reference sequences.
- Feature importance is model-specific and does not establish causation.
- The cryptographic demonstrations reproduce specific failure scenarios; they do not prove that the classifier can predict private-key compromise.
- Experiments use synthetic data and disposable keys, not production secrets or third-party systems.

---

## 11. Future Work

- Expand the range of controlled randomness defects.
- Evaluate additional statistical features and ML approaches.
- Strengthen generalization testing across unseen configurations.
- Extend model explainability and experiment comparisons.
- Develop an interactive dashboard for exploring results.

---

## License

This project is released under the [MIT License](LICENSE).
