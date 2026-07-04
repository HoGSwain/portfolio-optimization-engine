"""
Storage layer.

Persists the optimal portfolio weights, the sampled efficient frontier, and a
JSON run-metadata file (tickers, source, risk-free rate, short-selling flag,
timestamp, checksums, versions) for reproducibility — mirroring the fmde/pae
storage/metadata pattern.

Output filenames are distinct from fmde's per-ticker price files and pae's
metrics file, and directory arguments resolve ``SETTINGS`` at call time (never
as import-time defaults), so overrides are always honored.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Sequence

import pandas as pd

from poe.config import OPTIMIZATION_VERSION, PACKAGE_VERSION, SETTINGS


def _checksum(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def save_weights_csv(
    frame: pd.DataFrame, directory: Optional[Path] = None, filename: str = "optimal_weights.csv"
) -> Path:
    directory = directory if directory is not None else SETTINGS.processed_dir
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename
    frame.to_csv(path, index=False)
    return path


def save_frontier_csv(
    frame: pd.DataFrame, directory: Optional[Path] = None, filename: str = "efficient_frontier.csv"
) -> Path:
    directory = directory if directory is not None else SETTINGS.processed_dir
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename
    frame.to_csv(path, index=False)
    return path


def save_run_metadata(
    tickers: Sequence[str],
    source: str,
    risk_free_rate: float,
    allow_short: bool,
    weights_csv: Optional[Path],
    frontier_csv: Optional[Path],
    directory: Optional[Path] = None,
    filename: str = "optimization_metadata.json",
) -> Path:
    directory = directory if directory is not None else SETTINGS.metadata_dir
    directory.mkdir(parents=True, exist_ok=True)
    meta = {
        "tickers": list(tickers),
        "source": source,
        "annual_risk_free_rate": risk_free_rate,
        "allow_short": allow_short,
        "annualization_factor": SETTINGS.annualization_factor,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "weights_checksum_md5": _checksum(weights_csv) if weights_csv else None,
        "frontier_checksum_md5": _checksum(frontier_csv) if frontier_csv else None,
        "package_version": PACKAGE_VERSION,
        "optimization_version": OPTIMIZATION_VERSION,
    }
    path = directory / filename
    with open(path, "w") as f:
        json.dump(meta, f, indent=2)
    return path


def save_all(
    weights_frame: pd.DataFrame,
    frontier_frame: pd.DataFrame,
    tickers: Sequence[str],
    source: str,
    risk_free_rate: float,
    allow_short: bool,
    processed_dir: Optional[Path] = None,
    metadata_dir: Optional[Path] = None,
) -> dict:
    """Write the weights table + efficient frontier + run metadata."""
    weights_csv = save_weights_csv(weights_frame, processed_dir)
    frontier_csv = save_frontier_csv(frontier_frame, processed_dir)
    meta_path = save_run_metadata(
        tickers, source, risk_free_rate, allow_short, weights_csv, frontier_csv, metadata_dir
    )
    return {"weights_csv": weights_csv, "frontier_csv": frontier_csv, "metadata": meta_path}
