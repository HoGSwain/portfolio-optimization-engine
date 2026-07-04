# Contributing to POE

This repository follows the AIFEL portfolio engineering standards.

## Workflow
1. Fork/branch from `main`.
2. Install dev dependencies: `pip install -e ".[dev]"`.
3. Run tests: `pytest -v --cov=poe`.
4. Run linting/formatting: `ruff check src tests` and `black src tests`.
5. Update `docs/` if you change methodology or add a design decision.
6. Update `CHANGELOG.md`.
7. Open a pull request describing the problem, the change, and how it was validated.

## Code style
- Format with `black` (line length 100).
- Lint with `ruff`.
- Every public function needs a docstring explaining *why*, not just *what*.
- Every new design decision (optimization formulation, parameter default) must be added to `docs/assumptions.md`.

## Optimization
- Every optimization method must have its formulation and parameter justification in `docs/methodology.md`.
- Every method must be covered by a test validating it against a closed-form solution or a mathematical invariant (e.g. weights sum to 1, minimum-variance volatility ≤ any other portfolio) — not merely that the solver returns.
