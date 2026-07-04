"""
Explainability layer.

Turns the optimization results into a deterministic, plain-language explanation
— the sixth AIFEL question ("Can you explain every financial conclusion the
system reaches?").

The narrative is generated deterministically from the actual optimizer outputs
(weights, volatilities, the covariance matrix), NOT by a language model — which,
narrating a model's output, would itself be an unauditable black box. Every
sentence is a reproducible function of the numbers. See docs/explainability.md.
"""

from dataclasses import dataclass, field
from typing import List, Sequence

import numpy as np
import pandas as pd

from poe.optimize.optimizer import OptimizedPortfolio


@dataclass
class Explanation:
    findings: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)

    def to_markdown(self) -> str:
        lines = ["## Explanation", ""]
        lines += [f"- {f}" for f in self.findings]
        lines += ["", "## Limitations & assumptions", ""]
        lines += [f"- {lim}" for lim in self.limitations]
        return "\n".join(lines)


def explain(
    portfolios: Sequence[OptimizedPortfolio],
    frontier: pd.DataFrame,
    cov: pd.DataFrame,
    source: str,
    allow_short: bool,
    risk_free_rate: float,
) -> Explanation:
    """Deterministic, plain-language explanation of an optimization run."""
    by_name = {p.name: p for p in portfolios}
    min_var = by_name.get("minimum_variance")
    tangency = by_name.get("maximum_sharpe")
    equal = by_name.get("equal_weight")

    avg_single_vol = float(np.sqrt(np.diag(np.asarray(cov, dtype=float))).mean())

    findings = []
    if min_var is not None:
        findings.append(
            f"The minimum-variance portfolio achieves {min_var.volatility:.1%} volatility — "
            f"below the {avg_single_vol:.1%} average single-asset volatility, which is the "
            f"gain from diversification. It ignores expected returns, so it is the most robust "
            f"of the three to estimation error."
        )
    if tangency is not None:
        top = tangency.weights.sort_values(ascending=False).head(2)
        tilt = ", ".join(f"{name} {w:.0%}" for name, w in top.items())
        findings.append(
            f"The maximum-Sharpe (tangency) portfolio reaches Sharpe {tangency.sharpe:.2f} at "
            f"{tangency.volatility:.1%} volatility by tilting toward {tilt}."
        )
    if tangency is not None and equal is not None:
        findings.append(
            f"Versus naive equal weighting (Sharpe {equal.sharpe:.2f}), optimization improves "
            f"the risk-adjusted return to {tangency.sharpe:.2f}."
        )
    lo = frontier.loc[frontier["volatility"].idxmin()]
    findings.append(
        f"The efficient frontier's minimum volatility is {lo['volatility']:.1%} (at "
        f"{lo['return']:.1%} return); every frontier point is the lowest-risk portfolio "
        f"attainable for its target return."
    )

    limitations = [
        "Mean-variance optimization is sensitive to the expected-return estimate μ (here "
        "historical means, which are noisy); the tangency portfolio is far more affected by "
        "this than the minimum-variance portfolio.",
    ]
    if source == "synthetic":
        limitations.append(
            "Synthetic tickers are seeded independently (≈uncorrelated), so the covariance "
            "matrix is near-diagonal and there is no correlation structure to exploit. Use "
            "`--source yfinance` for correlated real assets."
        )
    limitations += [
        f"Short selling is {'allowed' if allow_short else 'disabled'}; the weights are "
        f"conditional on that constraint and on a flat {risk_free_rate:.1%} risk-free rate.",
        "Inputs are historical; the optimal weights are not forecasts of future performance.",
        "This engine supports human portfolio decisions; it does not execute trades or make "
        "investment decisions.",
    ]
    return Explanation(findings=findings, limitations=limitations)
