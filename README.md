 <div align="center">

# 🔬 BitScope

### Learning-Assisted Cryptographic Randomness Analysis Laboratory

**Investigating randomness defects through statistical analysis, machine learning, and cryptographic experiments.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Open%20BitScope-FF4B4B?logo=streamlit)](https://bitscope-crypto.streamlit.app/)

**[🚀 Launch BitScope Dashboard](https://bitscope-crypto.streamlit.app/)**

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://www.python.org/)
[![ML](https://img.shields.io/badge/Machine%20Learning-scikit--learn-orange)](https://scikit-learn.org/)
[![Dashboard](https://img.shields.io/badge/Interactive%20Dashboard-Streamlit-FF4B4B?logo=streamlit)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-33%20Passing-brightgreen)](#testing)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Statistical Analysis · Machine Learning · Cryptographic Impact**

</div>

---

## 🧭 Overview

BitScope is an experimental cryptography and machine learning project that studies how defective randomness patterns can be identified through statistical feature extraction and machine learning, and how certain randomness failures can affect cryptographic systems.

It combines controlled randomness generators, a feature extraction pipeline, supervised and unsupervised learning, and isolated RSA and ECDSA vulnerability demonstrations.

The project also includes an interactive Streamlit dashboard for exploring datasets, evaluating models, analyzing custom binary sequences, and running cryptographic experiments.

## ⚡ Project at a Glance

| Component | Implementation |
|---|---:|
| Dataset samples | 600 |
| Generator categories | 6 |
| Statistical features | 17 |
| Random Forest accuracy | 78.15% |
| Isolation Forest accuracy | 81.11% |
| Automated tests | 33 passing |
| ML approaches | Supervised + Unsupervised |
| Cryptographic experiments | RSA + ECDSA |
| Interactive dashboard | 6 modules |

---

## 🖥️ Interactive Dashboard

BitScope includes a multi-module dashboard built with **Streamlit and Plotly**.

The dashboard provides an interactive interface for exploring the complete experimental pipeline.

| Dashboard module | Functionality |
|---|---|
| Lab Overview | Project summary, dataset statistics, and key findings |
| Dataset & Features | Generator distribution, feature exploration, and raw records |
| ML Evaluation | Model metrics, confusion matrices, and feature importance |
| Live Sequence Analyzer | Generate or enter binary sequences and examine predictions |
| Cryptographic Impact Lab | Run RSA shared-prime and ECDSA nonce-reuse experiments |
| Reports & Verification | Visual reports, experiment metrics, and downloadable results |

### Dashboard Preview

**01 — Lab Overview**

![BitScope Lab Overview](docs/screenshots/overview.png)

**02 — Dataset & Feature Explorer**

![Dataset Explorer](docs/screenshots/dataset-explorer.png)

**03 — Live Sequence Analyzer**

![Live Sequence Analyzer](docs/screenshots/live-analyzer.png)

**04 — Cryptographic Impact Lab**

![Cryptographic Impact Lab](docs/screenshots/crypto-lab.png)

### Live Sequence Analysis

The analyzer supports six built-in sequence generators and custom binary input.

It extracts statistical features, generates visualizations, and runs both trained models on supported 4096-bit sequences.

**Analysis includes:**
- Ones and zeros distribution
- Runs and transitions
- Autocorrelation
- Byte distribution
- Feature profile
- Random Forest classification
- Isolation Forest anomaly detection

> Model predictions are experimental classifications, not proofs of cryptographic security.

### Cryptographic Impact Laboratory

Two controlled demonstrations connect randomness failures with concrete cryptographic consequences:

- RSA shared-prime detection using GCD.
- ECDSA private-key recovery under deliberately reused nonces.

Both demonstrations use disposable local test keys.

---

## 🏗️ Experimental Architecture

```mermaid
flowchart TD
    A["Controlled Randomness Generators"] --> B["Dataset Builder"]
    B --> C["Statistical Feature Extraction"]
    C --> D["Processed Dataset"]
    D --> E["Training and Testing"]
    E --> F["Random Forest"]
    E --> G["Isolation Forest"]
    F --> H["Model Evaluation"]
    G --> H
    H --> I["Experiment Reports"]

    J["Streamlit Dashboard"] --> K["Dataset Explorer"]
    J --> L["Live Sequence Analyzer"]
    J --> M["ML Evaluation"]
    J --> N["Cryptographic Impact Lab"]
    J --> O["Reports and Verification"]

    L --> C
    L --> F
    L --> G

    P["Disposable Test Keys"] --> Q["RSA Shared-Prime Experiment"]
    P --> R["ECDSA Nonce-Reuse Experiment"]
```

The machine learning pipeline and cryptographic demonstrations are separate experiments. The classifier does not predict whether a private key has been compromised.

---

## 🎲 Dataset and Randomness Generators

BitScope currently uses six controlled generator categories.

| Generator | Description |
|---|---|
| Secure Reference | OS-backed randomness using Python's `secrets` module |
| Weak Seed | Reproducible sequences from a seeded pseudorandom generator |
| Biased | Sequences generated with an increased probability of 1s |
| Repeating | Periodic binary patterns |
| Correlated | Sequences with dependence between consecutive bits |
| Reduced Space | Sequences generated from a restricted symbol space |

### Dataset Configuration

- 600 samples in total.
- 100 samples per generator category.
- 4,096 bits per sample.
- Configuration-aware training and testing separation.
- 330 training samples and 270 testing samples.

### Dataset Distribution

![Dataset Distribution](reports/dataset_distribution.png)

---

## 📊 Statistical Feature Extraction

The feature extraction engine calculates 17 numerical features from binary sequences.

| Feature group | Features |
|---|---|
| Bit distribution | Ones ratio, zeros ratio, monobit statistic |
| Bit transitions | Runs count, transition ratio |
| Correlation | Lag-1, lag-2, lag-3, lag-4, lag-8 |
| Repetition | Repeated-pair ratio, four-bit repetition ratio |
| Sequence structure | Longest run, sequence length |
| Block analysis | Block-frequency variance |
| Byte analysis | Unique-byte ratio, byte entropy |

These features describe observable statistical properties. They are not direct measurements of cryptographic unpredictability.

---

## 🤖 Machine Learning Experiments

### 1. Random Forest — Supervised Classification

The Random Forest classifier identifies the six generator categories.

| Evaluation metric | Result |
|---|---:|
| Accuracy | **78.15%** |
| Balanced accuracy | **80.33%** |
| Macro F1-score | **80.33%** |

#### Confusion Matrix

![Random Forest Confusion Matrix](reports/random_forest_confusion_matrix.png)

The classifier identifies the deliberately constructed biased, correlated, reduced-space, and repeating configurations effectively.

Distinguishing weak-seed sequences from secure-reference sequences remains difficult.

### 2. Isolation Forest — Anomaly Detection

The Isolation Forest is trained using secure-reference training samples and evaluated against the test dataset.

| Evaluation metric | Result |
|---|---:|
| Accuracy | **81.11%** |
| Balanced accuracy | **79.91%** |
| F1-score | **87.59%** |

#### Confusion Matrix

![Isolation Forest Confusion Matrix](reports/isolation_forest_confusion_matrix.png)

#### Detection by Generator

| Generator | Detection rate |
|---|---:|
| Biased | 100% |
| Correlated | 100% |
| Reduced Space | 100% |
| Repeating | 100% |
| Secure Reference | 22% flagged |
| Weak Seed | 20% flagged |

The detector also flags some legitimate secure-reference samples, demonstrating the possibility of false positives.

### 3. Feature Importance

The Random Forest feature-importance analysis highlights the features that contributed most to its classification decisions.

![Feature Importance](reports/feature_importance.png)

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

## 🔐 Cryptographic Impact Demonstrations

These experiments demonstrate how specific randomness failures can undermine cryptographic mechanisms.

### RSA Shared-Prime Detection

**Implementation:** `src/crypto/rsa_demo.py`

If two RSA moduli share a prime factor, calculating their greatest common divisor can reveal that factor.

The experiment:

1. Generates disposable RSA test material.
2. Constructs two RSA moduli with a deliberately shared prime.
3. Calculates their GCD.
4. Recovers both moduli's prime factors.
5. Reconstructs both private keys.
6. Verifies the reconstructed keys through encryption and decryption.

**Verification: 6/6 checks passed.**

### ECDSA Nonce Reuse

**Implementation:** `src/crypto/ecdsa_demo.py`

ECDSA signatures depend on a per-signature nonce. Reusing the same nonce across different messages can expose the signing private key.

The experiment:

1. Generates a disposable ECDSA key.
2. Signs two different messages using the same nonce.
3. Verifies both signatures.
4. Recovers the reused nonce mathematically.
5. Recovers the private key.
6. Checks that the recovered public key matches the original.

**Verification: 5/5 checks passed.**

Both demonstrations use local disposable test keys. They are not intended for production cryptography or third-party key analysis.

---

## 📁 Experiment Reporting

BitScope includes an automated reporting module.

Run:

```powershell
python -m src.reporting.generate_report
```

Generated outputs:

| Output | Description |
|---|---|
| `dataset_distribution.png` | Dataset distribution |
| `random_forest_confusion_matrix.png` | Random Forest evaluation |
| `isolation_forest_confusion_matrix.png` | Isolation Forest evaluation |
| `feature_importance.png` | Feature importance |
| `metrics.json` | Machine-readable experiment metrics |
| `experiment_report.md` | Experiment report |

All outputs are stored in `reports/`.

The dashboard's Reports & Verification module also provides access to these results and downloads.

---

## ⚙️ Installation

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

If PowerShell blocks environment activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

---

## ▶️ Running BitScope

Run all commands from the repository root.

### Launch the interactive dashboard

```powershell
streamlit run dashboard/app.py
```

Streamlit will provide a local URL, normally:

```text
http://localhost:8501
```

### Run the experimental pipeline

**Step 1 — Generate dataset**

```powershell
python -m src.dataset_builder --samples-per-class 100 --bits 4096 --output data/raw/bit_sequences.csv
```

**Step 2 — Extract features**

```powershell
python -m src.analysis.analyze_dataset
```

**Step 3 — Train models**

```powershell
python -m src.analysis.train_models
```

**Step 4 — Generate reports**

```powershell
python -m src.reporting.generate_report
```

**Step 5 — Run cryptographic demonstrations**

```powershell
python -m src.crypto.ecdsa_demo
python -m src.crypto.rsa_demo
```

### Testing

```powershell
python -m pytest -v
```

**Current verified result: 33 passed.**

---

## 🗂️ Repository Structure

```text
BitScope/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── dashboard/
│   ├── assets/
│   │   └── styles.css
│   ├── services/
│   │   ├── crypto_runner.py
│   │   ├── data_loader.py
│   │   └── inference.py
│   ├── views/
│   │   ├── overview.py
│   │   ├── dataset_explorer.py
│   │   ├── ml_evaluation.py
│   │   ├── live_analyzer.py
│   │   ├── crypto_lab.py
│   │   └── reports_view.py
│   └── app.py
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
├── reports/
├── docs/
│   └── screenshots/
│       ├── overview.png
│       ├── dataset-explorer.png
│       ├── live-analyzer.png
│       └── crypto-lab.png
├── .streamlit/
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

---

## ⚠️ Research Limitations

- Statistical randomness does not establish cryptographic unpredictability.
- ML performance depends on the generators, configurations, features, and sample sizes represented in the dataset.
- The reduced-space generator is a deliberately constructed structural defect, not a model of every possible weak random-number generator.
- Weak-seed and secure-reference sequences can be statistically difficult to distinguish.
- Anomaly detection can flag legitimate reference sequences.
- Feature importance is model-specific and does not establish causation.
- ML predictions do not establish whether a cryptographic private key is compromised.
- The experiments use synthetic data and disposable keys, not production secrets or third-party systems.

---

## 🚀 Future Work

- Expand the range of controlled randomness defects.
- Evaluate additional statistical features and machine learning approaches.
- Strengthen generalization testing across unseen generator configurations.
- Explore additional anomaly detection and explainability techniques.
- Extend cryptographic experiments to other controlled failure scenarios.

---

## 📜 License

This project is released under the [MIT License](LICENSE).

<div align="center">

**BitScope — Study the randomness. Understand the weakness. Explore the impact.**

[🚀 Live Dashboard](https://bitscope-crypto.streamlit.app/) · [GitHub Repository](https://github.com/madesh405/BitScope)

</div>