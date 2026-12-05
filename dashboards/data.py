"""Leitura dos CSVs de reports/datasets, a mesma base usada pelas consultas e pelos notebooks."""

from datetime import date
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "reports" / "datasets"
MANIFEST_PATH = DATASET_DIR / "manifest.json"


def read_dataset(domain: str, name: str) -> pd.DataFrame:
    """Lê reports/datasets/<domain>/<name>.csv."""
    path = DATASET_DIR / domain / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"{path.relative_to(ROOT).as_posix()} não existe. "
            "Gere os CSVs com: uv run --locked --env-file .env python -m scripts.export_datasets"
        )
    return pd.read_csv(path)


def read_data_base() -> date:
    """Data-base da carga, registrada no manifesto."""
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return date.fromisoformat(manifest["data_base"])


load = st.cache_data(read_dataset, show_spinner=False)
load_data_base = st.cache_data(read_data_base, show_spinner=False)
