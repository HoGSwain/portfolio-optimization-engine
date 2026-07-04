import pandas as pd
import pytest

from poe.optimize import optimizer as O


def test_all_methods_sum_to_one(three_assets):
    mu, cov = three_assets
    weights = [
        O.min_variance_weights(cov, allow_short=False),
        O.min_variance_weights(cov, allow_short=True),
        O.max_sharpe_weights(mu, cov, 0.02, allow_short=False),
        O.max_sharpe_weights(mu, cov, 0.02, allow_short=True),
    ]
    for w in weights:
        assert w.sum() == pytest.approx(1.0)


def test_long_only_weights_non_negative(three_assets):
    mu, cov = three_assets
    for w in (
        O.min_variance_weights(cov, allow_short=False),
        O.max_sharpe_weights(mu, cov, 0.02, allow_short=False),
    ):
        assert (w >= -1e-9).all()


def test_describe_portfolio_bundle(two_assets):
    mu, cov = two_assets
    p = O.describe_portfolio("test", pd.Series([0.5, 0.5], index=["A", "B"]), mu, cov, 0.0)
    assert p.name == "test"
    assert p.expected_return == pytest.approx(0.125)
    assert {"portfolio", "expected_return", "volatility", "sharpe", "w_A", "w_B"} <= set(
        p.to_dict().keys()
    )
