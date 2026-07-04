# Architecture

## Pipeline Flow

```
        User (CLI: `poe optimize AAPL MSFT GOOG --source synthetic`)
                              │
                              ▼
                   poe.pipeline.run_optimization()
                              │
                              ▼
      1. Source (poe.source.returns_source) ──► Project 2 (pae) ──► Project 1 (fmde)
         get aligned returns; derive μ, Σ         get_returns_frame     run_pipeline
                              │
                              ▼
      2. Optimize (poe.optimize.optimizer)
         min-variance · max-Sharpe (tangency) · efficient frontier
                              │
                              ▼
      3. Cross-check (reuse pae.metrics)
         realized metrics on returns @ weights  (ex-ante == ex-post)
                              │
                              ▼
      4. Storage (poe.storage.manager)     5. Reporting (poe.reporting.report)
         optimal_weights.csv + frontier +     optimization_report.md (Markdown)
         metadata
```

## The dependency boundary

POE's only contact with data and metrics is `poe.source.returns_source`
(imports `pae.source.get_returns_frame`) and, for the ex-post cross-check,
`pae.metrics`. Everything above the source layer sees only μ, Σ, and weight
vectors. How returns are sourced, cleaned, or measured is entirely Projects 1–2.

## Module responsibilities

| Layer | Module | Responsibility | Output |
|---|---|---|---|
| Source | `poe.source.returns_source` | Call pae for aligned returns; derive μ, Σ | `DataFrame`, (`Series`, `DataFrame`) |
| Optimize | `poe.optimize.optimizer` | Min-variance, tangency, frontier, portfolio stats | Ticker-indexed weight `Series` |
| Storage | `poe.storage.manager` | Persist weights + frontier + metadata w/ checksums | File paths |
| Reporting | `poe.reporting.report` | Render a Markdown optimization report | `.md` file |
| Orchestration | `poe.pipeline` | Wire source → optimize → cross-check → persist → report | `OptimizationResult` |
| Interface | `poe.main` (Typer CLI) | `poe optimize`, `poe info` | stdout / files |
| Config | `poe.config` | Shared settings (252, risk-free rate, short flag) | `Settings` |

## Relationship to the AIFEL portfolio

- **Project 1 (fmde)** — cleaned market data.
- **Project 2 (pae)** — returns and performance/risk metrics.
- **Project 3 (this repo)** — turns μ and Σ into optimal portfolios, reusing
  Project 2's metrics to verify each portfolio's realized performance.
