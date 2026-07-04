"""
Mean-variance optimization core.

Pure functions on an annualized expected-return vector ``mu`` and annualized
covariance matrix ``cov``. Weights are returned as ticker-indexed pandas Series
so per-asset allocations can never be silently misaligned. Every formula and
convention is documented in ``docs/methodology.md``.

Two solution paths:
  * ``allow_short=True`` uses the analytical closed-form solutions (only the
    budget constraint ``Σw = 1``; weights may be negative). These are exact and
    are what the closed-form unit tests validate.
  * ``allow_short=False`` (default) adds a no-short-sales bound ``w ≥ 0`` and
    solves the quadratic program with scipy SLSQP.
"""

from dataclasses import dataclass
from typing import List, Optional

import numpy as np
import pandas as pd
from scipy.optimize import minimize

_SLSQP_OPTS = {"maxiter": 1000, "ftol": 1e-12}


def _vec(x) -> np.ndarray:
    return np.asarray(x, dtype=float).ravel()


def _mat(x) -> np.ndarray:
    return np.asarray(x, dtype=float)


def _index(mu=None, cov=None) -> Optional[List]:
    if isinstance(mu, pd.Series):
        return list(mu.index)
    if isinstance(cov, pd.DataFrame):
        return list(cov.index)
    return None


def _series(weights: np.ndarray, index) -> pd.Series:
    return pd.Series(weights, index=index) if index is not None else pd.Series(weights)


def _clean_long_only(w: np.ndarray, tol: float = 1e-9) -> np.ndarray:
    """Clip the tiny negative/near-zero weights SLSQP leaves behind and
    renormalize so the weights sum to exactly 1."""
    w = np.asarray(w, dtype=float)
    w[w < tol] = 0.0
    total = w.sum()
    return w / total if total > 0 else w


# --- Portfolio statistics -------------------------------------------------


def portfolio_return(weights, mu) -> float:
    """Expected annualized return of a portfolio: w · μ."""
    return float(_vec(weights) @ _vec(mu))


def portfolio_variance(weights, cov) -> float:
    """Annualized variance of a portfolio: wᵀ Σ w."""
    w = _vec(weights)
    return float(w @ _mat(cov) @ w)


def portfolio_volatility(weights, cov) -> float:
    """Annualized volatility of a portfolio: √(wᵀ Σ w)."""
    return float(np.sqrt(max(portfolio_variance(weights, cov), 0.0)))


def portfolio_sharpe(weights, mu, cov, risk_free_rate: float = 0.0) -> float:
    """Sharpe ratio of a portfolio: (w·μ − r_f) / √(wᵀ Σ w)."""
    vol = portfolio_volatility(weights, cov)
    if vol == 0:
        return float("nan")
    return (portfolio_return(weights, mu) - risk_free_rate) / vol


# --- Optimizers -----------------------------------------------------------


def min_variance_weights(cov, allow_short: bool = False) -> pd.Series:
    """Global minimum-variance portfolio weights (ticker-indexed).

    Closed form when shorting is allowed: ``w = Σ⁻¹1 / (1ᵀΣ⁻¹1)``.
    """
    matrix = _mat(cov)
    n = matrix.shape[0]
    index = _index(cov=cov)
    if allow_short:
        ones = np.ones(n)
        inv = np.linalg.inv(matrix)
        w = inv @ ones / (ones @ inv @ ones)
    else:
        w = _min_variance_qp(matrix)
    return _series(w, index)


def max_sharpe_weights(
    mu, cov, risk_free_rate: float = 0.0, allow_short: bool = False
) -> pd.Series:
    """Tangency (maximum-Sharpe) portfolio weights (ticker-indexed).

    Closed form when shorting is allowed: ``w ∝ Σ⁻¹(μ − r_f·1)``, normalized to
    sum to 1. Raises if the normalization denominator ``1ᵀΣ⁻¹(μ−r_f) ≤ 0`` (in
    which case no positive-Sharpe fully-invested tangency portfolio exists).
    """
    m = _vec(mu)
    matrix = _mat(cov)
    n = len(m)
    index = _index(mu=mu, cov=cov)
    if allow_short:
        excess = m - risk_free_rate
        inv = np.linalg.inv(matrix)
        raw = inv @ excess
        denom = np.ones(n) @ raw
        if denom <= 0:
            raise ValueError(
                "Tangency portfolio is undefined for these inputs "
                "(1ᵀΣ⁻¹(μ−r_f) ≤ 0); no positive-Sharpe fully-invested tangency exists."
            )
        w = raw / denom
    else:
        w = _max_sharpe_qp(m, matrix, risk_free_rate)
    return _series(w, index)


def efficient_frontier(
    mu,
    cov,
    n_points: int = 25,
    allow_short: bool = False,
    risk_free_rate: float = 0.0,
) -> pd.DataFrame:
    """Sample the efficient frontier by minimizing variance at each of
    ``n_points`` target returns spanning the feasible range ``[min μ, max μ]``.

    Targets are clamped to that range because, for a fully-invested long-only
    portfolio, achievable returns are exactly the convex hull of the asset
    returns; asking for a return outside it is infeasible.
    """
    m = _vec(mu)
    matrix = _mat(cov)
    index = _index(mu=mu, cov=cov)
    names = index if index is not None else list(range(len(m)))
    targets = np.linspace(m.min(), m.max(), n_points)
    rows = []
    for t in targets:
        w = _min_variance_for_target(m, matrix, float(t), allow_short)
        rows.append(
            {
                "target_return": float(t),
                "return": portfolio_return(w, m),
                "volatility": portfolio_volatility(w, matrix),
                "sharpe": portfolio_sharpe(w, m, matrix, risk_free_rate),
                **{f"w_{name}": float(wi) for name, wi in zip(names, w)},
            }
        )
    return pd.DataFrame(rows)


# --- scipy QP helpers -----------------------------------------------------


def _min_variance_qp(matrix: np.ndarray) -> np.ndarray:
    n = matrix.shape[0]
    x0 = np.full(n, 1.0 / n)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1.0}]
    res = minimize(
        lambda w: w @ matrix @ w,
        x0,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * n,
        constraints=cons,
        options=_SLSQP_OPTS,
    )
    if not res.success:
        raise RuntimeError(f"min-variance optimization failed: {res.message}")
    return _clean_long_only(res.x)


def _max_sharpe_qp(m: np.ndarray, matrix: np.ndarray, rf: float) -> np.ndarray:
    n = len(m)
    x0 = np.full(n, 1.0 / n)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1.0}]

    def neg_sharpe(w):
        vol = np.sqrt(max(w @ matrix @ w, 1e-18))
        return -(w @ m - rf) / vol

    res = minimize(
        neg_sharpe,
        x0,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * n,
        constraints=cons,
        options=_SLSQP_OPTS,
    )
    if not res.success:
        raise RuntimeError(f"max-Sharpe optimization failed: {res.message}")
    return _clean_long_only(res.x)


def _min_variance_for_target(
    m: np.ndarray, matrix: np.ndarray, target: float, allow_short: bool
) -> np.ndarray:
    n = len(m)
    # Feasible warm start: a convex combination of the lowest- and
    # highest-return assets that achieves the target return exactly. Seeding
    # SLSQP with a feasible point makes corner targets (target = min μ or
    # max μ, a single-asset solution) converge reliably.
    i_min, i_max = int(np.argmin(m)), int(np.argmax(m))
    x0 = np.full(n, 1.0 / n)
    if m[i_max] > m[i_min]:
        alpha = float(np.clip((target - m[i_min]) / (m[i_max] - m[i_min]), 0.0, 1.0))
        x0 = np.zeros(n)
        x0[i_max] = alpha
        x0[i_min] = 1.0 - alpha
    bounds = None if allow_short else [(0.0, 1.0)] * n
    cons = [
        {"type": "eq", "fun": lambda w: w.sum() - 1.0},
        {"type": "eq", "fun": lambda w, t=target: w @ m - t},
    ]
    res = minimize(
        lambda w: w @ matrix @ w,
        x0,
        method="SLSQP",
        bounds=bounds,
        constraints=cons,
        options=_SLSQP_OPTS,
    )
    w = res.x
    # For a convex QP, SLSQP occasionally returns "Positive directional
    # derivative for linesearch" at the actual optimum (it cannot prove descent)
    # — a spurious failure flag. Accept the point if it is feasible; only raise
    # when it genuinely violates the constraints.
    feasible = (
        abs(float(w.sum()) - 1.0) < 1e-6
        and abs(float(w @ m) - target) < 1e-5
        and (allow_short or bool((w >= -1e-6).all()))
    )
    if not (res.success or feasible):
        raise RuntimeError(f"frontier optimization failed at target={target:.4f}: {res.message}")
    return w if allow_short else _clean_long_only(w)


# --- Bundle ---------------------------------------------------------------


@dataclass
class OptimizedPortfolio:
    name: str
    weights: pd.Series
    expected_return: float
    volatility: float
    sharpe: float

    def to_dict(self) -> dict:
        row = {
            "portfolio": self.name,
            "expected_return": self.expected_return,
            "volatility": self.volatility,
            "sharpe": self.sharpe,
        }
        row.update({f"w_{k}": float(v) for k, v in self.weights.items()})
        return row


def describe_portfolio(
    name: str, weights, mu, cov, risk_free_rate: float = 0.0
) -> OptimizedPortfolio:
    """Bundle a weight vector's expected return, volatility, and Sharpe."""
    series = (
        weights
        if isinstance(weights, pd.Series)
        else _series(_vec(weights), _index(mu=mu, cov=cov))
    )
    return OptimizedPortfolio(
        name=name,
        weights=series,
        expected_return=portfolio_return(series, mu),
        volatility=portfolio_volatility(series, cov),
        sharpe=portfolio_sharpe(series, mu, cov, risk_free_rate),
    )
