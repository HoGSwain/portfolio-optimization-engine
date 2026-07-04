import pandas as pd
import pytest

from poe.optimize import optimizer as O


def test_min_variance_is_inverse_variance_weighting(two_assets):
    _, cov = two_assets
    w = O.min_variance_weights(cov, allow_short=True)
    # uncorrelated: w_i ∝ 1/σ_i²  ->  (1/0.04)/(1/0.04 + 1/0.09)
    denom = 1 / 0.04 + 1 / 0.09
    assert w["A"] == pytest.approx((1 / 0.04) / denom, abs=1e-9)
    assert w["B"] == pytest.approx((1 / 0.09) / denom, abs=1e-9)
    assert w.sum() == pytest.approx(1.0)


def test_min_variance_long_only_matches_closed_form(two_assets):
    _, cov = two_assets
    ws = O.min_variance_weights(cov, allow_short=True)
    wl = O.min_variance_weights(cov, allow_short=False)
    pd.testing.assert_series_equal(wl, ws, atol=1e-6, check_names=False)


def test_min_variance_sums_to_one(three_assets):
    _, cov = three_assets
    for short in (True, False):
        assert O.min_variance_weights(cov, allow_short=short).sum() == pytest.approx(1.0)


def test_min_variance_vol_not_above_equal_weight(three_assets):
    mu, cov = three_assets
    equal = pd.Series(1 / len(mu), index=mu.index)
    mv = O.min_variance_weights(cov, allow_short=False)
    assert O.portfolio_volatility(mv, cov) <= O.portfolio_volatility(equal, cov) + 1e-12


def test_min_variance_vol_literal(two_assets):
    _, cov = two_assets
    mv = O.min_variance_weights(cov, allow_short=True)
    # 2 uncorrelated: min variance = 1/(1/σ1² + 1/σ2²) = 1/36.111 = 0.0276923; vol = 0.1664101
    assert O.portfolio_volatility(mv, cov) == pytest.approx(0.1664101, abs=1e-6)
