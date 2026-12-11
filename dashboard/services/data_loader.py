import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"


def get_project_path(*parts):
    return PROJECT_ROOT.joinpath(*parts)


def get_processed_path(filename):
    return PROCESSED_DIR / filename


def get_report_path(filename):
    return REPORTS_DIR / filename


def load_features():
    path = get_processed_path("features.csv")
    if not path.exists():
        raise FileNotFoundError(f"Feature dataset not found: {path}")
    return pd.read_csv(path)


def load_metrics():
    path = get_report_path("metrics.json")
    if not path.exists():
        raise FileNotFoundError(f"Metrics file not found: {path}")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_experiment_report():
    path = get_report_path("experiment_report.md")
    if not path.exists():
        raise FileNotFoundError(f"Experiment report not found: {path}")
    return path.read_text(encoding="utf-8")


def get_report_image(filename):
    path = get_report_path(filename)
    return path if path.exists() else None