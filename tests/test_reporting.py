import pandas as pd

from poe.config import SETTINGS
from poe.optimize.optimizer import describe_portfolio
from poe.reporting.report import generate_report


def test_report_contains_expected_sections(two_assets):
    mu, cov = two_assets
    portfolios = [
        describe_portfolio(
            "minimum_variance", pd.Series([0.7, 0.3], index=["A", "B"]), mu, cov, 0.02
        ),
        describe_portfolio("equal_weight", pd.Series([0.5, 0.5], index=["A", "B"]), mu, cov, 0.02),
    ]
    frontier = pd.DataFrame(
        [
            {"target_return": 0.10, "return": 0.10, "volatility": 0.20, "sharpe": 0.40},
            {"target_return": 0.15, "return": 0.15, "volatility": 0.30, "sharpe": 0.50},
        ]
    )
    path = generate_report(
        portfolios, {}, frontier, ["A", "B"], "synthetic", 0.02, False, SETTINGS.reports_dir
    )
    text = path.read_text(encoding="utf-8")
    assert "Portfolio Optimization Report" in text
    assert "Minimum variance" in text
    assert "Efficient frontier" in text
    assert "Weights" in text
