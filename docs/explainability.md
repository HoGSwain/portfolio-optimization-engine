# Explainability & Governance

The sixth AIFEL question: **"Can you explain every financial conclusion the
system reaches?"** This document answers it for POE and doubles as the
governance record. Explainability = *understanding*; governance =
*accountability*.

## How explanations are produced (and why not an LLM)

`poe.explain.explain()` converts each run's optimizer outputs into a
plain-language `Explanation` (findings + limitations), exposed on
`OptimizationResult.explanation` and appended to every `reports/*.md`.

The narrative is generated **deterministically** from the actual weights,
volatilities, and covariance matrix — not a language model. An LLM narrating a
model's output would itself be an unauditable black box (an invented "the
tangency tilts to X because Y" replaces an auditable weight vector with an
unverifiable story). Every sentence here is a reproducible function of the
numbers; an LLM may later *rephrase* them but must never be their source.

## The three levels of explainability

- **Data** — provenance is inherited through Project 2 → Project 1 (source,
  timestamp, checksum, versions). POE never re-sources or re-cleans.
- **Model** — every formulation (minimum-variance, tangency, the efficient
  frontier), the closed-form vs SLSQP choice, and the `ddof=1` convention are
  justified in `docs/methodology.md` and validated in `docs/validation.md`,
  including the ex-ante == ex-post identity against Project 2.
- **Decision** — the `Explanation` says, in plain language, *why* the
  minimum-variance portfolio lowers risk, *how* the tangency portfolio reaches
  its Sharpe, how optimization beats equal weighting, and the assumptions behind
  those conclusions.

## Limitations & human oversight

- Mean-variance optimization is sensitive to the expected-return estimate μ
  (historical means are noisy); the minimum-variance portfolio is far more robust
  than the tangency portfolio.
- On synthetic data the covariance is near-diagonal (uncorrelated tickers) — no
  correlation structure to exploit; use a live source for real assets.
- Weights are **historical-input-based, not forecasts**.
- **This engine supports human portfolio decisions; it does not execute trades
  or make investment decisions.**

## Explainability & governance checklist

**Explainability**
- [x] Problem clearly defined (README §1–2)
- [x] Financial concepts explained in plain language (`explain()`, `docs/methodology.md`)
- [x] Mathematical formulations documented (`docs/methodology.md`)
- [x] Parameters/constraints justified (`docs/assumptions.md`)
- [x] Outputs include human-readable interpretation (`Explanation` in every report)
- [x] Limitations disclosed (this file, `Explanation.limitations`)
- [x] Alternatives discussed (`docs/assumptions.md`, `docs/references.md`)

**Governance**
- [x] Data provenance recorded (inherited via Projects 1–2)
- [x] Optimization version tagged (`OPTIMIZATION_VERSION`)
- [x] Dependencies declared **and pinned** (`pae` git dep pinned to a commit SHA)
- [x] Tests pass in CI (Linux + Windows × Python 3.10/3.12)
- [x] Validation against closed-form solutions/invariants (`docs/validation.md`)
- [x] Reproduction steps complete (README §4)
- [ ] Fairness/bias assessment — **N/A**: POE makes no decisions about people.
