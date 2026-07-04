# Changelog

All notable changes to this project are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]
### Added
- Explainability layer (`poe.explain`): a deterministic, plain-language
  interpretation of the optimization (the diversification gain, the tangency
  tilt, vs equal weighting) plus limitations/assumptions, generated from the
  actual values, exposed on `OptimizationResult.explanation` and appended to
  every Markdown report. The sixth AIFEL question.
- `docs/explainability.md` with the explainability & governance checklist.
### Changed
- Pinned the `pae` git dependency to a specific commit for reproducible builds.

## [0.1.0] - 2026-07-04
### Added
- Initial release of the Portfolio Optimization Engine (POE), AIFEL Project 3.
- Depends on Project 2 (`pae`) as a real git dependency (which pulls Project 1,
  `fmde`): aligned returns come from `pae.source.get_returns_frame`, and each
  optimized portfolio's realized metrics are computed with `pae.metrics`.
- Mean-variance optimization: minimum-variance and maximum-Sharpe (tangency)
  portfolios and the efficient frontier, with long-only (scipy SLSQP) and
  short-selling (closed-form) solution paths.
- Portfolio statistics: expected return, volatility, Sharpe.
- Storage layer: `optimal_weights.csv` + `efficient_frontier.csv` + JSON metadata.
- Reporting layer: Markdown optimization report cross-checking ex-ante vs
  ex-post (Project 2) figures.
- Typer CLI (`poe optimize`, `poe info`).
- Test suite (35 tests) validating every method against closed-form solutions
  and invariants (inverse-variance weighting, tangency = max Sharpe, U-shaped
  frontier, weights sum to 1, ex-ante == ex-post identity).
- Reproducible efficient-frontier / weights charts, sample data, and screenshots.
- CI (GitHub Actions) running pytest/ruff/black on Linux + Windows × Python 3.10/3.12.
