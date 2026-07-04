"""
Reporting layer.

Renders the optimization results into a human-readable Markdown report dropped
into ``reports/`` (and screenshotted for the README / LinkedIn post), mirroring
the fmde/pae reporting style. Each optimal portfolio is shown with both its
ex-ante figures (from the optimizer) and its ex-post figures (from Project 2's
metrics on the realized return series) — they should agree.
"""

from pathlib import Path
from typing import Dict, Optional, Sequence

import pandas as pd

from poe.explain import Explanation
from poe.optimize.optimizer import OptimizedPortfolio

_LABEL = {
    "minimum_variance": "Minimum variance",
    "maximum_sharpe": "Maximum Sharpe (tangency)",
    "equal_weight": "Equal weight",
}


def _pct(x: Optional[float]) -> str:
    return "N/A" if x is None or pd.isna(x) else f"{x:.2%}"


def _num(x: Optional[float]) -> str:
    return "N/A" if x is None or pd.isna(x) else f"{x:.3f}"


def generate_report(
    portfolios: Sequence[OptimizedPortfolio],
    realized: Dict[str, "object"],
    frontier: pd.DataFrame,
    tickers: Sequence[str],
    source: str,
    risk_free_rate: float,
    allow_short: bool,
    output_dir: Path,
    explanation: Optional[Explanation] = None,
    filename: str = "optimization_report.md",
) -> Path:
    asset_order = list(portfolios[0].weights.index)

    lines = [
        "# Portfolio Optimization Report",
        "",
        f"**Source:** {source}  ",
        f"**Assets:** {', '.join(asset_order)}  ",
        f"**Annual risk-free rate:** {risk_free_rate:.2%}  ",
        f"**Short selling:** {'allowed' if allow_short else 'disabled (long-only)'}",
        "",
        "## Optimal portfolios",
        "",
        "Ex-ante figures are from the optimizer; realized figures are Project 2's "
        "metrics on the actual `returns @ weights` series (they match).",
        "",
        "| Portfolio | Exp. return | Volatility | Sharpe | Realized return | Realized vol |",
        "|---|---|---|---|---|---|",
    ]
    for p in portfolios:
        r = realized.get(p.name)
        lines.append(
            f"| {_LABEL.get(p.name, p.name)} | {_pct(p.expected_return)} | "
            f"{_pct(p.volatility)} | {_num(p.sharpe)} | "
            f"{_pct(getattr(r, 'annualized_return', None))} | "
            f"{_pct(getattr(r, 'annualized_volatility', None))} |"
        )

    lines += [
        "",
        "## Weights",
        "",
        "| Portfolio | " + " | ".join(asset_order) + " |",
        "|---|" + "---|" * len(asset_order),
    ]
    for p in portfolios:
        cells = " | ".join(_pct(p.weights.get(a, 0.0)) for a in asset_order)
        lines.append(f"| {_LABEL.get(p.name, p.name)} | {cells} |")

    # Frontier summary
    lo = frontier.loc[frontier["volatility"].idxmin()]
    hi_sharpe = frontier.loc[frontier["sharpe"].idxmax()]
    lines += [
        "",
        "## Efficient frontier",
        "",
        f"- Points sampled: {len(frontier)}",
        f"- Minimum-volatility point: {_pct(lo['volatility'])} volatility at {_pct(lo['return'])} return",
        f"- Best-Sharpe point on frontier: {_num(hi_sharpe['sharpe'])} "
        f"({_pct(hi_sharpe['volatility'])} vol, {_pct(hi_sharpe['return'])} return)",
        f"- Target-return range: {_pct(frontier['return'].min())} to {_pct(frontier['return'].max())}",
        "",
        "## Notes",
        "",
        "- Returns/volatility are annualized with a 252-trading-day factor (reused "
        "from Projects 1-2).",
        "- The **minimum-variance** portfolio minimizes `wᵀΣw`; the **tangency** "
        "portfolio maximizes the Sharpe ratio; **equal weight** is a naive baseline.",
        f"- Short selling is {'allowed' if allow_short else 'disabled'}; long-only "
        "problems are solved with scipy SLSQP, the closed-form solutions apply when "
        "shorting is allowed.",
        "- Synthetic tickers are seeded independently (≈uncorrelated), so the "
        "covariance matrix is near-diagonal and diversification gains are limited by "
        "construction. Use `--source yfinance` for correlated real assets. See "
        "[`docs/methodology.md`](../docs/methodology.md).",
        "",
    ]

    if explanation is not None:
        lines += ["", explanation.to_markdown(), ""]

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
