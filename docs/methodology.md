# Methodology

POE implements mean-variance (Markowitz) portfolio optimization. Every method
below is defined with its formulation, the exact convention used, and a
justification for each parameter. All functions live in `poe.optimize.optimizer`
and operate on two inputs derived from Project 2's aligned returns:

- **μ** — the annualized expected-return vector (`mean(daily returns) × 252`).
- **Σ** — the annualized covariance matrix (`cov(daily returns, ddof=1) × 252`).

## Conventions

- **Annualization factor `P = 252`**, reused from Projects 1–2 for consistency.
  Mean returns scale linearly (`× P`); (co)variances scale linearly (`× P`).
- **`ddof = 1`** sample covariance (pandas default). This makes the ex-ante
  variance identity `wᵀΣw = Var(returns @ w) × P` exact against Project 2's
  ddof=1 volatility, which POE uses as a cross-check.
- **Fully invested:** weights sum to 1 (`Σwᵢ = 1`).
- **Short selling:** disabled by default (`wᵢ ≥ 0`). Enabling it removes the
  non-negativity bound and admits the analytical closed-form solutions.

## Portfolio statistics

For weights `w`:

```
expected return  = w · μ
variance         = wᵀ Σ w
volatility       = √(wᵀ Σ w)
Sharpe ratio     = (w · μ − r_f) / √(wᵀ Σ w)
```

## Minimum-variance portfolio

The fully-invested portfolio with the lowest variance.

- **Closed form (shorting allowed):**
  ```
  w = Σ⁻¹ 1 / (1ᵀ Σ⁻¹ 1)
  ```
  For uncorrelated assets this reduces to **inverse-variance weighting**,
  `wᵢ ∝ 1/σᵢ²` — a useful, hand-checkable special case.
- **Long-only:** minimize `wᵀΣw` subject to `Σwᵢ = 1, wᵢ ≥ 0` via scipy SLSQP.

The minimum-variance portfolio's volatility is, by construction, ≤ that of any
other fully-invested portfolio (e.g. equal weight).

## Maximum-Sharpe (tangency) portfolio

The fully-invested portfolio with the highest Sharpe ratio — the point where a
line from the risk-free rate is tangent to the efficient frontier.

- **Closed form (shorting allowed):**
  ```
  w ∝ Σ⁻¹ (μ − r_f·1),  normalized so 1ᵀw = 1
  ```
  The normalization denominator `1ᵀΣ⁻¹(μ − r_f·1)` must be **> 0**; when it is
  ≤ 0 (all assets have poor excess returns) no positive-Sharpe fully-invested
  tangency portfolio exists and POE raises rather than return a nonsensical
  (min-Sharpe) portfolio.
- **Long-only:** maximize the Sharpe ratio subject to `Σwᵢ = 1, wᵢ ≥ 0` via SLSQP.

## Efficient frontier

The set of minimum-variance portfolios for each achievable target return. POE
samples `n_frontier_points` (default 25) target returns spanning `[min μ, max μ]`
and, at each, minimizes `wᵀΣw` subject to `Σwᵢ = 1` and `w · μ = target` (plus
`wᵢ ≥ 0` when long-only).

- Targets are **clamped to `[min μ, max μ]`**: for a fully-invested long-only
  portfolio the achievable return is exactly the convex hull of the asset
  returns, so a target outside that range is infeasible.
- The frontier is **U-shaped in (volatility, return)**: volatility falls to the
  global minimum-variance point, then rises. Only the branch *above* the
  minimum-variance return is efficient.
- Each target is seeded with a feasible warm start (a two-asset mix achieving
  the target), and a feasible SLSQP result is accepted even when the solver's
  `success` flag is spuriously false at a convex optimum.

## Risk-free rate

`Settings.annual_risk_free_rate` (default **2%**) enters the tangency portfolio
and Sharpe reporting. Source and rationale are identical to Project 2 (a flat
placeholder for the offline synthetic sample; a live 3-month Treasury rate from
FRED **DGS3MO** for real runs). See Project 2's `docs/methodology.md`.

## Expected-return estimation caveat

Mean-variance optimization is famously sensitive to the expected-return
estimate μ. POE uses historical sample means, which are noisy; the
**minimum-variance** portfolio (which ignores μ) is far more robust to
estimation error than the **tangency** portfolio. This is a property of the
method, documented here honestly rather than hidden.

## A note on synthetic-data covariance

fmde's synthetic provider seeds each ticker independently, so synthetic tickers
are ≈uncorrelated and Σ is near-diagonal. Diversification still lowers
volatility (≈ σ/√N for N similar assets), which the sample efficient frontier
shows, but there is no correlation structure to exploit. Use `--source yfinance`
for correlated real assets. See `docs/validation.md`.
