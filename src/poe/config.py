"""
Central configuration for the Portfolio Optimization Engine (POE).

Mirrors ``fmde.config`` / ``pae.config``: a single dataclass-based settings
object so every optimization run records exactly how it was parameterized.
Portfolio-wide conventions (the 252-day annualization factor, the risk-free
rate) are reused from the earlier projects for consistency — see
``docs/assumptions.md``.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

PACKAGE_VERSION = "0.1.0"
OPTIMIZATION_VERSION = "1.0.0"  # bump when optimization definitions change


@dataclass
class Settings:
    data_dir: Path = Path("data")
    reports_dir: Path = Path("reports")

    # Populated in __post_init__
    raw_dir: Path = field(init=False)
    cleaned_dir: Path = field(init=False)
    processed_dir: Path = field(init=False)
    sample_dir: Path = field(init=False)
    metadata_dir: Path = field(init=False)

    # Reused identically from Projects 1-2: 252 US equity trading days/year.
    annualization_factor: int = 252

    # Flat annual risk-free rate for the tangency (max-Sharpe) portfolio and
    # Sharpe reporting; overridable per run. See docs/methodology.md.
    annual_risk_free_rate: float = 0.02

    # Simple (arithmetic) returns, matching pae — portfolio return is the
    # weighted average of constituents' simple returns.
    default_return_type: str = "arithmetic"  # "arithmetic" | "log"

    # Long-only is the default (no short sales); set True to allow shorting,
    # which enables the analytical closed-form solutions.
    allow_short: bool = False

    # Number of points sampled along the efficient frontier.
    n_frontier_points: int = 25

    default_start: str = "2018-01-01"
    default_end: Optional[str] = None  # None => today

    def __post_init__(self) -> None:
        self.raw_dir = self.data_dir / "raw"
        self.cleaned_dir = self.data_dir / "cleaned"
        self.processed_dir = self.data_dir / "processed"
        self.sample_dir = self.data_dir / "sample"
        self.metadata_dir = self.data_dir / "metadata"
        for d in (
            self.raw_dir,
            self.cleaned_dir,
            self.processed_dir,
            self.sample_dir,
            self.metadata_dir,
            self.reports_dir,
        ):
            d.mkdir(parents=True, exist_ok=True)


SETTINGS = Settings()
