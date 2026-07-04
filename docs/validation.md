# Validation

Every optimization method is validated by the test suite (`pytest -v`) against
either a **closed-form solution** or a **mathematical invariant** — never merely
that the solver returns.

## Closed-form / literal checks

Using two uncorrelated assets (σ² = 0.04, 0.09; μ = 0.10, 0.15):

| Quantity | Expected |
|---|---|
| Minimum-variance weights | inverse-variance: `[25, 11.11] / 36.11 = [0.6923, 0.3077]` |
| Minimum-variance volatility | `√(1 / (1/0.04 + 1/0.09)) = 0.166410` |
| Tangency weights (r_f=0) | `Σ⁻¹μ = [2.5, 1.667]` → `[0.60, 0.40]` |
| Tangency Sharpe (r_f=0) | `√(SR₁² + SR₂²) = √0.5 = 0.7071` |
| Portfolio volatility (equal weight) | `√(0.25·0.04 + 0.25·0.09) = 0.180278` |

## Invariant checks

| Method | Invariant |
|---|---|
| All methods | weights sum to 1 |
| Long-only | all weights ≥ 0 |
| Minimum variance | volatility ≤ equal-weight volatility (and ≤ any other portfolio) |
| Tangency | Sharpe ≥ min-variance and equal-weight Sharpe |
| Tangency | raises when `1ᵀΣ⁻¹(μ−r_f) ≤ 0` (undefined) |
| Frontier | weights sum to 1 at every point; endpoints are single-asset volatilities |
| Frontier | minimum sampled volatility equals the min-variance portfolio's |
| Frontier | volatility is non-decreasing on the branch above the min-variance return |
| Pipeline | ex-ante `wᵀΣw` == Project 2's ex-post `Var(returns @ w)` (and return) to 1e-9 |

## Isolation

The test-suite `conftest.py` autouse fixture redirects **all three** projects'
output directories (poe, pae, fmde) to a per-test temp directory, so running the
suite never writes into the tracked repository.

## Data-source caveat

The committed sample uses fmde's synthetic provider, whose tickers are
uncorrelated (near-diagonal Σ). Diversification still lowers volatility (the
sample frontier reaches ≈12.8% from ≈24% single-asset volatility), but there is
no correlation structure to exploit. The optimizer *code* is proven correct by
the closed-form/invariant tests above; correlated behavior requires real data
(`--source yfinance`).
