# Portfolio Optimization Engine (POE)

[![CI](https://github.com/HoGSwain/portfolio-optimization-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/HoGSwain/portfolio-optimization-engine/actions/workflows/ci.yml)

**AIFEL Project 3 — AI-Augmented Financial Engineering Laboratory**

Mean-variance (Markowitz) portfolio optimization — the **minimum-variance** and
**maximum-Sharpe (tangency)** portfolios and the **efficient frontier** — built
**on top of** Projects 1–2. POE re-implements no data acquisition, cleaning,
return, or metric computation: it imports Project 2
([`pae`](https://github.com/HoGSwain/portfolio-analytics-engine)) for aligned
returns and metrics, which imports Project 1
([`fmde`](https://github.com/HoGSwain/financial-market-data-engine)) for data.

![Efficient frontier](screenshots/01_efficient_frontier.png)

---

## 1. Problem

Given several assets, which mix should you hold? Two portfolios with the same
assets can have wildly different risk: naive equal weighting ignores that some
assets are more volatile and some move together. The classic answer —
Markowitz mean-variance optimization — needs an expected-return vector and a
covariance matrix, a correct quadratic-program formulation, and careful
handling of constraints (fully invested, no shorting) that trip up naive
solvers.

## 2. Why It Matters

Allocation is where analytics becomes a decision. The **minimum-variance** and
**maximum-Sharpe** portfolios and the **efficient frontier** are the standard
tools for turning "here is each asset's return and risk" into "here is how much
to hold." Getting the formulation wrong — mismatched `ddof`, an infeasible
target, a solver that silently returns garbage at a corner, a tangency formula
that flips sign — produces confidently wrong allocations. POE formulates each
method carefully, validates it against closed-form solutions, and cross-checks
every optimized portfolio's *realized* performance using Project 2's metrics.

## 3. Solution

### Methodology
A four-stage pipeline (full detail in [`docs/architecture.md`](docs/architecture.md)):

1. **Source** — `poe.source.returns_source` calls Project 2's
   `get_returns_frame` for aligned returns and derives the annualized mean
   vector **μ** and covariance matrix **Σ**.
2. **Optimize** — `poe.optimize.optimizer` computes the minimum-variance and
   maximum-Sharpe portfolios and the efficient frontier (long-only via scipy
   SLSQP; closed-form when shorting is allowed).
3. **Cross-check** — each portfolio's realized `returns @ weights` series is run
   through Project 2's metrics; ex-ante and ex-post return/volatility match to
   floating point.
4. **Storage & Reporting** — a weights CSV, a frontier CSV + JSON metadata, and
   a Markdown report.

### Key formulas
- **Minimum variance** = `argmin wᵀΣw` s.t. `Σw = 1` — closed form `Σ⁻¹1 / 1ᵀΣ⁻¹1`
- **Tangency** = `argmax (w·μ − r_f)/√(wᵀΣw)` — closed form `∝ Σ⁻¹(μ − r_f·1)`
- **Efficient frontier** = min variance at each target return in `[min μ, max μ]`

Every formulation and the risk-free-rate source are documented in
[`docs/methodology.md`](docs/methodology.md).

### Validation
- **38 automated tests** (`pytest`) validating every method against a closed-form
  solution or a mathematical invariant — e.g. minimum-variance is exactly
  inverse-variance weighting for uncorrelated assets, the tangency Sharpe equals
  `√(SR₁²+SR₂²)`, the frontier is U-shaped, all weights sum to 1, and the
  ex-ante `wᵀΣw` equals Project 2's ex-post `Var(returns @ w)` to 1e-9.
- Example run (`AAPL MSFT GOOG SPY`, synthetic, 2020–2024, long-only):

  | Portfolio | Ann. return | Volatility | Sharpe |
  |---|---|---|---|
  | Minimum variance | 14.96% | 12.78% | 1.01 |
  | Maximum Sharpe | 16.60% | 13.57% | 1.08 |
  | Equal weight | 15.02% | 12.79% | 1.02 |

  (See [`reports/optimization_report.md`](reports/optimization_report.md).
  Synthetic tickers are uncorrelated, so Σ is near-diagonal — diversification
  still cuts volatility from ~24% single-asset to ~12.8%, but there is no
  correlation structure to exploit. Use `--source yfinance` for correlated
  assets. See [`docs/methodology.md`](docs/methodology.md).)

## 4. Reproducibility

### Installation
```bash
git clone https://github.com/HoGSwain/portfolio-optimization-engine.git
cd portfolio-optimization-engine
pip install -e ".[dev]"     # pulls Projects 2 and 1 (pae, fmde) from GitHub automatically
```

### Running it
```bash
# Offline, deterministic — returns sourced through Projects 1-2
poe optimize AAPL MSFT GOOG SPY --start 2020-01-01 --end 2024-12-31 --source synthetic

# Allow short selling (closed-form solutions), custom risk-free rate
poe optimize AAPL MSFT GOOG --allow-short --risk-free-rate 0.03

# Configured defaults
poe info
```

Or from Python:
```python
from poe.pipeline import run_optimization
result = run_optimization(["AAPL", "MSFT", "GOOG", "SPY"], source="synthetic")
print(result.weights)
```

### Charts & sample data
[`notebooks/generate_charts.py`](notebooks/generate_charts.py) regenerates the
efficient-frontier and weights charts and `data/sample/` entirely offline
(headless matplotlib).

### Tests
```bash
pytest -v --cov=poe
```

### Screenshots
| | |
|---|---|
| ![Efficient frontier](screenshots/01_efficient_frontier.png) | ![Weights](screenshots/02_weights.png) |

## 5. Design Decisions

Every significant choice — why depend on Project 2 rather than re-implement
sourcing, mean-variance scope, closed-form vs SLSQP, long-only default, `ddof=1`
and the ex-ante/ex-post identity, ticker-indexed weights, raising on an undefined
tangency, distinct output filenames — is documented with full reasoning in
**[`docs/assumptions.md`](docs/assumptions.md)**.

## 6. Explainability

Every run emits a deterministic, plain-language **explanation** of its results —
the sixth AIFEL question, *"Can you explain every financial conclusion the
system reaches?"* `poe.explain.explain()` states why the minimum-variance
portfolio lowers risk (the diversification gain), how the tangency portfolio
reaches its Sharpe (which assets it tilts toward), and how optimization compares
to naive equal weighting — plus an explicit limitations list (mean-variance's
sensitivity to expected-return estimates, the uncorrelated-synthetic caveat,
historical-not-predictive, human oversight). It is exposed on
`OptimizationResult.explanation`, appended to every report, and generated from
the actual numbers — never by a language model. Full detail plus the
explainability & governance checklist is in
**[`docs/explainability.md`](docs/explainability.md)**.

---

## Repository Structure
```
portfolio-optimization-engine/
├── README.md, LICENSE, pyproject.toml, requirements.txt, CHANGELOG.md, CONTRIBUTING.md
├── data/{raw, cleaned, processed, sample, metadata}/
├── docs/{architecture, methodology, validation, assumptions, explainability, api, references}.md
├── src/poe/{source, optimize, storage, reporting, utils}/ + explain.py
├── tests/                  # 38 passing pytest tests
├── notebooks/              # reproducible chart-generation script
├── reports/                # generated Markdown optimization report
├── screenshots/            # efficient frontier + weights charts
└── app/                    # reserved for a future lightweight UI
```

## Depends on

**Project 2** — [Portfolio Analytics Engine](https://github.com/HoGSwain/portfolio-analytics-engine)
(`pae @ git+https://github.com/HoGSwain/portfolio-analytics-engine.git`), which
depends on **Project 1** — [Financial Market Data Engine](https://github.com/HoGSwain/financial-market-data-engine).

## Future Improvements
- Additional objectives: risk parity, maximum diversification, target-risk.
- Covariance shrinkage (Ledoit-Wolf) to tame estimation error.
- Turnover / transaction-cost and sector constraints.
- A minimal Streamlit app in `app/` for interactive frontier exploration.

## License
MIT — see [`LICENSE`](LICENSE).

---

*This is Project 3 of the AI-Augmented Financial Engineering Laboratory (AIFEL)
portfolio. It imports Project 2 (`pae`) directly rather than rebuilding return
sourcing or metrics.*
