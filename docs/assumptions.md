# Design Decisions & Assumptions

Every significant technical choice in POE is recorded here, as required by the
AIFEL portfolio standard ("Can you explain every decision?").

## Depend on Project 2 (which depends on Project 1)

**Decision:** POE performs no acquisition, cleaning, return computation, or
metric computation. It imports `pae.source.get_returns_frame` (Project 2) for
aligned returns and `pae.metrics` for realized performance; Project 2 in turn
imports Project 1 (`fmde`).

**Why:** Reuse over reimplementation. The 1→2→3 chain keeps one tested data
pipeline and one tested set of metrics across the whole portfolio, and lets POE
focus solely on the optimization layer. The dependency is pinned in
`pyproject.toml` and its install is verified by CI.

## Mean-variance (Markowitz) scope

**Decision:** Implement minimum-variance, maximum-Sharpe (tangency), and the
efficient frontier — classical mean-variance optimization.

**Why:** It is the foundational portfolio-construction framework and the natural
Project-3 step on top of Project 2's returns/risk metrics. Later projects (Risk
Analytics, etc.) build on the same μ/Σ inputs.

## Closed form for shorting, SLSQP for long-only

**Decision:** When shorting is allowed, use the analytical closed-form solutions;
when long-only (default), solve the quadratic program with scipy SLSQP.

**Why:** The closed forms are exact and give unit tests a ground truth. Long-only
adds an inequality constraint (`w ≥ 0`) with no general closed form, so a QP
solver is required. scipy SLSQP is light (no heavy convex-solver dependency) and
sufficient at this problem size.

## Long-only is the default

**Decision:** `allow_short = False` by default.

**Why:** Most practical mandates prohibit short sales; long-only weights are also
directly interpretable as allocations. Shorting is one flag away and is what the
closed-form tests exercise.

## ddof=1 covariance; ex-ante == ex-post identity

**Decision:** Σ uses pandas' ddof=1 covariance × 252.

**Why:** It makes `wᵀΣw` identical to `Var(returns @ w) × 252` (Project 2's
ddof=1 volatility squared), so the optimizer's ex-ante figures and Project 2's
ex-post metrics agree exactly — a strong cross-check that also validates the
dependency reuse.

## Weights as ticker-indexed Series

**Decision:** Every weight vector is a `pandas.Series` indexed by ticker.

**Why:** μ, Σ, weights, and the realized return series must all share the same
asset order; carrying a bare array risks silent per-asset misassignment.

## Raise on an undefined tangency

**Decision:** The closed-form tangency raises when `1ᵀΣ⁻¹(μ−r_f) ≤ 0`.

**Why:** In that case the "tangency" formula points to the minimum-Sharpe
direction — returning it silently would be wrong. Surfacing the condition is the
honest choice (it occurs on down markets where no asset beats the risk-free rate).

## Distinct output filenames; late-bound directories

**Decision:** POE writes `optimal_weights.csv`, `efficient_frontier.csv`, and
`optimization_metadata.json`; storage directory arguments resolve `SETTINGS` at
call time.

**Why:** Distinct names avoid collision with fmde's `{ticker}.csv` and pae's
`portfolio_metrics.csv` in a shared `data/` tree; late binding ensures test and
programmatic directory overrides are honored (a bug that occurred in Project 1).
