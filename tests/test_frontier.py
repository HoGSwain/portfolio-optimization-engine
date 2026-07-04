import numpy as np
import pytest

from poe.optimize import optimizer as O


def test_frontier_weights_sum_to_one(three_assets):
    mu, cov = three_assets
    fr = O.efficient_frontier(mu, cov, n_points=15, allow_short=False)
    wcols = [c for c in fr.columns if c.startswith("w_")]
    assert np.allclose(fr[wcols].sum(axis=1).to_numpy(), 1.0, atol=1e-6)


def test_frontier_minimum_vol_matches_min_variance_portfolio(three_assets):
    mu, cov = three_assets
    fr = O.efficient_frontier(mu, cov, n_points=51, allow_short=False)
    mv = O.min_variance_weights(cov, allow_short=False)
    assert fr["volatility"].min() == pytest.approx(O.portfolio_volatility(mv, cov), abs=1e-3)


def test_frontier_endpoints_are_single_assets(two_assets):
    mu, cov = two_assets
    fr = O.efficient_frontier(mu, cov, n_points=11, allow_short=False)
    # target = min μ -> 100% A -> vol 0.20 ; target = max μ -> 100% B -> vol 0.30
    assert fr["volatility"].iloc[0] == pytest.approx(0.20, abs=1e-4)
    assert fr["volatility"].iloc[-1] == pytest.approx(0.30, abs=1e-4)


def test_frontier_upper_branch_is_monotonic(three_assets):
    mu, cov = three_assets
    fr = O.efficient_frontier(mu, cov, n_points=41, allow_short=False)
    mv_return = O.portfolio_return(O.min_variance_weights(cov, allow_short=False), mu)
    upper = fr[fr["return"] >= mv_return].sort_values("return")
    diffs = np.diff(upper["volatility"].to_numpy())
    # Above the minimum-variance return, volatility is non-decreasing (upper branch)
    assert (diffs >= -1e-6).all()


def test_frontier_targets_clamped_to_asset_range(three_assets):
    mu, cov = three_assets
    fr = O.efficient_frontier(mu, cov, n_points=10, allow_short=False)
    assert fr["target_return"].min() == pytest.approx(mu.min())
    assert fr["target_return"].max() == pytest.approx(mu.max())
    assert len(fr) == 10


def test_frontier_allow_short_runs(three_assets):
    mu, cov = three_assets
    fr = O.efficient_frontier(mu, cov, n_points=10, allow_short=True)
    wcols = [c for c in fr.columns if c.startswith("w_")]
    assert np.allclose(fr[wcols].sum(axis=1).to_numpy(), 1.0, atol=1e-6)
    assert len(fr) == 10
