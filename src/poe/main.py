"""
Command-line interface for the Portfolio Optimization Engine.

Usage:
    poe optimize AAPL MSFT GOOG --source synthetic
    poe optimize AAPL MSFT GOOG --allow-short --risk-free-rate 0.03
    poe info
"""

import sys
from typing import List, Optional

import typer

# Windows consoles default to a legacy code page (cp1252) that cannot encode
# the ✔/✘ status glyphs printed below; force UTF-8 on the standard streams so
# `poe optimize` behaves identically across platforms (fixed in Project 1).
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 - stream setup must never break import
        pass

from poe.config import PACKAGE_VERSION, SETTINGS  # noqa: E402
from poe.pipeline import run_optimization  # noqa: E402
from poe.utils.logging import logger  # noqa: E402

app = typer.Typer(help="Portfolio Optimization Engine (POE) — AIFEL Project 3")


@app.command()
def optimize(
    tickers: List[str] = typer.Argument(..., help="Two or more tickers, e.g. AAPL MSFT GOOG"),
    start: str = typer.Option(SETTINGS.default_start, help="Start date YYYY-MM-DD"),
    end: Optional[str] = typer.Option(None, help="End date YYYY-MM-DD (default: today)"),
    source: str = typer.Option("synthetic", help="fmde data source: 'synthetic' or 'yfinance'"),
    risk_free_rate: float = typer.Option(
        SETTINGS.annual_risk_free_rate, help="Annual risk-free rate (e.g. 0.03)"
    ),
    allow_short: bool = typer.Option(False, help="Allow short sales (negative weights)"),
) -> None:
    """Compute the minimum-variance, maximum-Sharpe, and equal-weight portfolios
    and the efficient frontier for a set of tickers."""
    try:
        result = run_optimization(
            tickers=tickers,
            start=start,
            end=end,
            source=source,
            risk_free_rate=risk_free_rate,
            allow_short=allow_short,
        )
    except Exception as exc:  # noqa: BLE001
        typer.secho(f"✘ optimization failed: {exc}", fg=typer.colors.RED)
        logger.exception("run_optimization failed")
        raise typer.Exit(code=1)

    for p in result.portfolios:
        weights = "  ".join(f"{k}={v:.1%}" for k, v in p.weights.items())
        typer.secho(
            f"✔ {p.name}: return={p.expected_return:.2%} vol={p.volatility:.2%} "
            f"Sharpe={p.sharpe:.2f} | {weights}",
            fg=typer.colors.GREEN,
        )
    typer.echo(f"weights   -> {result.storage_paths['weights_csv']}")
    typer.echo(f"frontier  -> {result.storage_paths['frontier_csv']}")
    typer.echo(f"report    -> {result.report_path}")


@app.command()
def info() -> None:
    """Show package/version and configured optimization defaults."""
    typer.echo(f"Portfolio Optimization Engine v{PACKAGE_VERSION}")
    typer.echo(f"  data_dir        = {SETTINGS.data_dir.resolve()}")
    typer.echo(f"  reports_dir     = {SETTINGS.reports_dir.resolve()}")
    typer.echo(f"  risk_free_rate  = {SETTINGS.annual_risk_free_rate}")
    typer.echo(f"  allow_short     = {SETTINGS.allow_short}")
    typer.echo(f"  frontier_points = {SETTINGS.n_frontier_points}")
    typer.echo(f"  annualization   = {SETTINGS.annualization_factor}")


if __name__ == "__main__":
    app()
