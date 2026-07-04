"""
Reproducible chart generation for the README / LinkedIn post.

Runs fully headless (matplotlib "Agg", no display) against fmde's offline
synthetic provider (sourced through pae), so it works on any machine or CI
runner. Writes PNGs to ``screenshots/`` and a small committed sample to
``data/sample/``.

Run from the repository root:  python notebooks/generate_charts.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: never open a window / never hang

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from poe.pipeline import run_optimization  # noqa: E402

TICKERS = ["AAPL", "MSFT", "GOOG", "SPY"]
START, END = "2020-01-01", "2024-12-31"

screenshots = Path("screenshots")
screenshots.mkdir(exist_ok=True)
sample_dir = Path("data/sample")
sample_dir.mkdir(parents=True, exist_ok=True)

result = run_optimization(TICKERS, start=START, end=END, source="synthetic")
mu, cov = result.mu, result.cov
frontier = result.frontier
by_name = {p.name: p for p in result.portfolios}

# 1) Efficient frontier with the individual assets and the key portfolios
plt.figure(figsize=(9, 6))
plt.plot(frontier["volatility"], frontier["return"], "-", color="navy", label="Efficient frontier")
for t in TICKERS:
    vol_t = float(np.sqrt(cov.loc[t, t]))
    plt.scatter(vol_t, mu[t], color="grey", zorder=3)
    plt.annotate(t, (vol_t, mu[t]), textcoords="offset points", xytext=(6, 4), fontsize=9)
plt.scatter(
    by_name["minimum_variance"].volatility,
    by_name["minimum_variance"].expected_return,
    marker="*", s=320, color="green", zorder=4, label="Minimum variance",
)
plt.scatter(
    by_name["maximum_sharpe"].volatility,
    by_name["maximum_sharpe"].expected_return,
    marker="*", s=320, color="red", zorder=4, label="Maximum Sharpe (tangency)",
)
plt.scatter(
    by_name["equal_weight"].volatility,
    by_name["equal_weight"].expected_return,
    marker="D", s=80, color="orange", zorder=4, label="Equal weight",
)
plt.xlabel("Annualized volatility")
plt.ylabel("Annualized return")
plt.title("Efficient frontier — synthetic, 2020–2024")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(screenshots / "01_efficient_frontier.png", dpi=120)
plt.close()

# 2) Portfolio weight allocations
port_order = ["minimum_variance", "maximum_sharpe", "equal_weight"]
labels = ["Min variance", "Max Sharpe", "Equal weight"]
x = np.arange(len(TICKERS))
width = 0.25
plt.figure(figsize=(9, 5))
for i, (name, label) in enumerate(zip(port_order, labels)):
    weights = by_name[name].weights
    plt.bar(x + (i - 1) * width, [weights.get(t, 0.0) for t in TICKERS], width, label=label)
plt.xticks(x, TICKERS)
plt.ylabel("Weight")
plt.title("Optimal portfolio weights")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(screenshots / "02_weights.png", dpi=120)
plt.close()

# Committed sample artifacts
frontier.to_csv(sample_dir / "efficient_frontier_sample.csv", index=False)
result.weights.to_csv(sample_dir / "optimal_weights_sample.csv", index=False)

print("screenshots:", sorted(p.name for p in screenshots.glob("*.png")))
print("samples:", sorted(p.name for p in sample_dir.glob("*.csv")))
