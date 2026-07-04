"""
Pipeline orchestrator.

The single entry point for portfolio optimization:
``from poe.pipeline import run_optimization``. It sources aligned returns from
Project 2 (``pae``), derives the annualized mean vector and covariance matrix,
computes the minimum-variance, maximum-Sharpe (tangency), and equal-weight
portfolios plus the efficient frontier, and — reusing Project 2's metrics —
reports each optimized portfolio's *realized* performance. It re-implements no
acquisition, cleaning, return, or metric computation.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Union

import pandas as pd
from pae.metrics.analytics import PortfolioMetrics, compute_metrics

from poe.config import SETTINGS
from poe.optimize.optimizer import (
    OptimizedPortfolio,
    describe_portfolio,
    efficient_frontier,
    max_sharpe_weights,
    min_variance_weights,
)
from poe.explain import explain, Explanation
from poe.reporting.report import generate_report
from poe.source.returns_source import annualized_moments, get_returns
from poe.storage.manager import save_all
from poe.utils.logging import logger


@dataclass
class OptimizationResult:
    tickers: List[str]
    source: str
    risk_free_rate: float
    allow_short: bool
    returns: pd.DataFrame
    mu: pd.Series
    cov: pd.DataFrame
    portfolios: List[OptimizedPortfolio]
    frontier: pd.DataFrame
    realized: Dict[str, PortfolioMetrics]
    weights: pd.DataFrame
    storage_paths: dict
    report_path: Path
    explanation: Explanation


def run_optimization(
    tickers: Union[str, Sequence[str]],
    start: str = SETTINGS.default_start,
    end: Optional[str] = None,
    source: str = "synthetic",
    risk_free_rate: Optional[float] = None,
    allow_short: Optional[bool] = None,
    n_frontier_points: Optional[int] = None,
    return_type: Optional[str] = None,
    periods_per_year: Optional[int] = None,
) -> OptimizationResult:
    """Optimize a portfolio over ``tickers`` and persist the results."""
    if isinstance(tickers, str):
        tickers = [tickers]
    tickers = list(dict.fromkeys(tickers))
    if len(tickers) < 2:
        raise ValueError("Portfolio optimization requires at least two tickers")

    risk_free_rate = SETTINGS.annual_risk_free_rate if risk_free_rate is None else risk_free_rate
    allow_short = SETTINGS.allow_short if allow_short is None else allow_short
    n_frontier_points = n_frontier_points or SETTINGS.n_frontier_points
    return_type = return_type or SETTINGS.default_return_type
    periods_per_year = periods_per_year or SETTINGS.annualization_factor

    logger.info(
        f"Optimizing {tickers} (source={source}, allow_short={allow_short}, rf={risk_free_rate:.4f})"
    )
    returns = get_returns(tickers, start, end, source, return_type)
    mu, cov = annualized_moments(returns, periods_per_year)

    min_var = describe_portfolio(
        "minimum_variance", min_variance_weights(cov, allow_short), mu, cov, risk_free_rate
    )
    tangency = describe_portfolio(
        "maximum_sharpe",
        max_sharpe_weights(mu, cov, risk_free_rate, allow_short),
        mu,
        cov,
        risk_free_rate,
    )
    equal = describe_portfolio(
        "equal_weight",
        pd.Series(1.0 / len(returns.columns), index=returns.columns),
        mu,
        cov,
        risk_free_rate,
    )
    portfolios = [min_var, tangency, equal]

    frontier = efficient_frontier(mu, cov, n_frontier_points, allow_short, risk_free_rate)

    # Reuse Project 2: compute each portfolio's REALIZED metrics from its actual
    # return series (returns @ weights). return/volatility/Sharpe should match
    # the ex-ante optimizer figures to floating point (a cross-check).
    realized: Dict[str, PortfolioMetrics] = {}
    for p in portfolios:
        series = returns @ p.weights
        realized[p.name] = compute_metrics(
            series, ticker=p.name, risk_free_rate=risk_free_rate, periods_per_year=periods_per_year
        )

    weights_frame = pd.DataFrame([p.to_dict() for p in portfolios])
    storage_paths = save_all(
        weights_frame,
        frontier,
        tickers,
        source,
        risk_free_rate,
        allow_short,
        SETTINGS.processed_dir,
        SETTINGS.metadata_dir,
    )
    explanation = explain(portfolios, frontier, cov, source, allow_short, risk_free_rate)
    report_path = generate_report(
        portfolios,
        realized,
        frontier,
        tickers,
        source,
        risk_free_rate,
        allow_short,
        SETTINGS.reports_dir,
        explanation,
    )

    logger.success(
        f"Optimization complete for {len(tickers)} assets -> {storage_paths['weights_csv']}"
    )
    return OptimizationResult(
        tickers=tickers,
        source=source,
        risk_free_rate=risk_free_rate,
        allow_short=allow_short,
        returns=returns,
        mu=mu,
        cov=cov,
        portfolios=portfolios,
        frontier=frontier,
        realized=realized,
        weights=weights_frame,
        storage_paths=storage_paths,
        report_path=report_path,
        explanation=explanation,
    )
