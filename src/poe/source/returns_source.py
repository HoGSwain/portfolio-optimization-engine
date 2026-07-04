"""
Returns-source adapter — the single point where POE depends on Project 2.

POE performs NO acquisition, cleaning, or return computation of its own. It
calls ``pae.source.fmde_source.get_returns_frame`` (Project 2), which sources
cleaned, aligned multi-ticker returns from Project 1 (``fmde``), and derives
the two inputs mean-variance optimization needs: the annualized expected-return
vector and the annualized covariance matrix.
"""

from typing import Iterable, Optional, Tuple

import pandas as pd
from pae.source.fmde_source import get_returns_frame

from poe.config import SETTINGS
from poe.utils.logging import logger


def get_returns(
    tickers: Iterable[str],
    start: str = SETTINGS.default_start,
    end: Optional[str] = None,
    source: str = "synthetic",
    return_type: str = SETTINGS.default_return_type,
) -> pd.DataFrame:
    """Aligned, NaN-free periodic returns (one column per ticker), sourced from
    Project 2 (which sources cleaned data from Project 1)."""
    logger.info(f"Sourcing aligned returns for {list(tickers)} via pae (source={source})")
    return get_returns_frame(tickers, start, end, source, return_type)


def annualized_moments(
    returns: pd.DataFrame,
    periods_per_year: int = SETTINGS.annualization_factor,
) -> Tuple[pd.Series, pd.DataFrame]:
    """Annualized expected-return vector (mean x P) and covariance matrix
    (sample covariance, ddof=1, x P), both indexed by ticker.

    Using pandas' ddof=1 covariance keeps the ex-ante variance identity
    ``wᵀ Σ w == Var(returns @ w)`` exact against pae's ddof=1 volatility.
    """
    mu = returns.mean() * periods_per_year
    cov = returns.cov() * periods_per_year  # pandas .cov() uses ddof=1
    return mu, cov
