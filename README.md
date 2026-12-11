# BitScope

**A learning-assisted laboratory for detecting randomness failures and studying their cryptographic impact.**

BitScope is an educational and experimental project that investigates how defective random-number generation can be detected and why it matters to cryptographic systems.

## Project goals

- Generate controlled reference and defective bit sequences.
- Measure statistical properties such as bias, repetition and correlation.
- Train and evaluate machine-learning models for identifying suspicious patterns.
- Demonstrate selected cryptographic failure modes using test keys and toy experiments.
- Report model performance, false alarms and limitations transparently.

> BitScope is a research/learning tool. Statistical tests and machine learning cannot prove that a sequence is cryptographically secure. Never use this project to generate production keys or audit third-party systems without permission.

## Current milestone

**Milestone 1 — project foundation and controlled data generation**

The initial implementation provides:
- Secure reference bits from Python's `secrets` module.
- Reproducible weak-seed, biased, repeating, correlated and reduced-space generators.
- A labelled CSV dataset builder.
- Unit tests for the generators and dataset builder.

## Windows 11 setup

Open this folder in VS Code. In the integrated PowerShell terminal:

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pytest -q
```

If PowerShell blocks activation, run this once in that terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

## Generate the first dataset

```powershell
python -m src.dataset_builder --samples-per-class 100 --bits 4096 --output data/raw/bit_sequences.csv
```

This creates 600 samples: 100 for each of the six generator classes.

To inspect the class counts:

```powershell
python -c "import pandas as pd; d=pd.read_csv('data/raw/bit_sequences.csv'); print(d.groupby('label').size())"
```

## Repository layout

```text
BitScope/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── experiments/
├── src/
│   ├── generators/
│   └── dataset_builder.py
├── tests/
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Planned milestones

1. Foundation and controlled data generation
2. Statistical feature extraction and baseline tests
3. Machine-learning detection and leakage-resistant evaluation
4. Cryptographic impact demonstrations
5. Explainable reports and dashboard

## License

MIT. See [LICENSE](LICENSE).
