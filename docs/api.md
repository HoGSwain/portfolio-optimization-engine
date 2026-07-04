# API Reference

## `poe.pipeline.run_optimization`

```python
run_optimization(
    tickers,                    # sequence of >= 2 tickers
    start=SETTINGS.default_start,
    end=None,                   # None => today
    source="synthetic",         # fmde source: "synthetic" | "yfinance"
    risk_free_rate=None,        # default: 0.02
    allow_short=None,           # default: False (long-only)
    n_frontier_points=None,     # default: 25
    return_type=None,           # default: "arithmetic"
    periods_per_year=None,      # default: 252
) -> OptimizationResult
```

`OptimizationResult` fields: `tickers`, `source`, `risk_free_rate`,
`allow_short`, `returns` (DataFrame), `mu` (Series), `cov` (DataFrame),
`portfolios` (`list[OptimizedPortfolio]` — minimum_variance, maximum_sharpe,
equal_weight), `frontier` (DataFrame), `realized` (`dict[str, PortfolioMetrics]`
from Project 2), `weights` (DataFrame), `storage_paths` (dict), `report_path`.

## `poe.optimize.optimizer`

```python
min_variance_weights(cov, allow_short=False) -> pd.Series
max_sharpe_weights(mu, cov, risk_free_rate=0.0, allow_short=False) -> pd.Series
efficient_frontier(mu, cov, n_points=25, allow_short=False, risk_free_rate=0.0) -> pd.DataFrame

portfolio_return(weights, mu) -> float
portfolio_variance(weights, cov) -> float
portfolio_volatility(weights, cov) -> float
portfolio_sharpe(weights, mu, cov, risk_free_rate=0.0) -> float

describe_portfolio(name, weights, mu, cov, risk_free_rate=0.0) -> OptimizedPortfolio
```

`OptimizedPortfolio` fields: `name`, `weights` (Series), `expected_return`,
`volatility`, `sharpe`; `.to_dict()`.

## `poe.source.returns_source`

```python
get_returns(tickers, start, end=None, source="synthetic",
            return_type="arithmetic") -> pd.DataFrame          # aligned, NaN-free
annualized_moments(returns, periods_per_year=252) -> (pd.Series, pd.DataFrame)  # μ, Σ
```

## CLI

```bash
poe optimize AAPL MSFT GOOG SPY --source synthetic
poe optimize AAPL MSFT GOOG --allow-short --risk-free-rate 0.03
poe info
```
