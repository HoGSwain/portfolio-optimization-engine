# Portfolio Optimization Report

**Source:** synthetic  
**Assets:** AAPL, MSFT, GOOG, SPY  
**Annual risk-free rate:** 2.00%  
**Short selling:** disabled (long-only)

## Optimal portfolios

Ex-ante figures are from the optimizer; realized figures are Project 2's metrics on the actual `returns @ weights` series (they match).

| Portfolio | Exp. return | Volatility | Sharpe | Realized return | Realized vol |
|---|---|---|---|---|---|
| Minimum variance | 14.96% | 12.78% | 1.013 | 14.96% | 12.78% |
| Maximum Sharpe (tangency) | 16.60% | 13.57% | 1.076 | 16.60% | 13.57% |
| Equal weight | 15.02% | 12.79% | 1.018 | 15.02% | 12.79% |

## Weights

| Portfolio | AAPL | MSFT | GOOG | SPY |
|---|---|---|---|---|
| Minimum variance | 26.29% | 24.54% | 23.88% | 25.28% |
| Maximum Sharpe (tangency) | 28.45% | 30.76% | 31.31% | 9.48% |
| Equal weight | 25.00% | 25.00% | 25.00% | 25.00% |

## Efficient frontier

- Points sampled: 25
- Minimum-volatility point: 12.79% volatility at 14.87% return
- Best-Sharpe point on frontier: 1.076 (13.66% vol, 16.69% return)
- Target-return range: 7.58% to 18.51%

## Notes

- Returns/volatility are annualized with a 252-trading-day factor (reused from Projects 1-2).
- The **minimum-variance** portfolio minimizes `wᵀΣw`; the **tangency** portfolio maximizes the Sharpe ratio; **equal weight** is a naive baseline.
- Short selling is disabled; long-only problems are solved with scipy SLSQP, the closed-form solutions apply when shorting is allowed.
- Synthetic tickers are seeded independently (≈uncorrelated), so the covariance matrix is near-diagonal and diversification gains are limited by construction. Use `--source yfinance` for correlated real assets. See [`docs/methodology.md`](../docs/methodology.md).


## Explanation

- The minimum-variance portfolio achieves 12.8% volatility — below the 24.8% average single-asset volatility, which is the gain from diversification. It ignores expected returns, so it is the most robust of the three to estimation error.
- The maximum-Sharpe (tangency) portfolio reaches Sharpe 1.08 at 13.6% volatility by tilting toward GOOG 31%, MSFT 31%.
- Versus naive equal weighting (Sharpe 1.02), optimization improves the risk-adjusted return to 1.08.
- The efficient frontier's minimum volatility is 12.8% (at 14.9% return); every frontier point is the lowest-risk portfolio attainable for its target return.

## Limitations & assumptions

- Mean-variance optimization is sensitive to the expected-return estimate μ (here historical means, which are noisy); the tangency portfolio is far more affected by this than the minimum-variance portfolio.
- Synthetic tickers are seeded independently (≈uncorrelated), so the covariance matrix is near-diagonal and there is no correlation structure to exploit. Use `--source yfinance` for correlated real assets.
- Short selling is disabled; the weights are conditional on that constraint and on a flat 2.0% risk-free rate.
- Inputs are historical; the optimal weights are not forecasts of future performance.
- This engine supports human portfolio decisions; it does not execute trades or make investment decisions.
