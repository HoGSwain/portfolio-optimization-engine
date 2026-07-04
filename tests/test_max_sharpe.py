import numpy as np
import pandas as pd
import pytest

from poe.optimize import optimizer as O


def test_tangency_closed_form(two_assets):
    mu, cov = two_assets
    w = O.max_sharpe_weights(mu, cov, 0.0, allow_short=True)
    # ∝ Σ⁻¹μ = [0.10/0.04, 0.15/0.09] = [2.5, 1.6667] -> normalized [0.6, 0.4]
    assert w["A"] == pytest.approx(0.6, abs=1e-9)
    assert w["B"] == pytest.approx(0.4, abs=1e-9)


def test_tangency_long_only_matches_closed_form(two_assets):
    mu, cov = two_assets
    ws = O.max_sharpe_weights(mu, cov, 0.0, allow_short=True)
    wl = O.max_sharpe_weights(mu, cov, 0.0, allow_short=False)
    pd.testing.assert_series_equal(wl, ws, atol=1e-5, check_names=False)


def test_tangency_has_the_highest_sharpe(two_assets):
    mu, cov = two_assets
    tan = O.max_sharpe_weights(mu, cov, 0.0, allow_short=True)
    tan_sr = O.portfolio_sharpe(tan, mu, cov, 0.0)
    mv = O.min_variance_weights(cov, allow_short=True)
    equal = pd.Series([0.5, 0.5], index=["A", "B"])
    assert tan_sr >= O.portfolio_sharpe(mv, mu, cov, 0.0) - 1e-9
    assert tan_sr >= O.portfolio_sharpe(equal, mu, cov, 0.0) - 1e-9


def test_tangency_max_sharpe_value(two_assets):
    mu, cov = two_assets
    tan = O.max_sharpe_weights(mu, cov, 0.0, allow_short=True)
    # 2 uncorrelated assets: max Sharpe = sqrt(SR1² + SR2²), SR1 = SR2 = 0.5 -> sqrt(0.5)
    assert O.portfolio_sharpe(tan, mu, cov, 0.0) == pytest.approx(np.sqrt(0.5), abs=1e-6)


def test_tangency_undefined_denominator_raises():
    # every excess return negative -> 1ᵀΣ⁻¹(μ−rf) < 0 -> no long tangency
    mu = pd.Series([0.01, 0.02], index=["A", "B"])
    cov = pd.DataFrame([[0.04, 0.0], [0.0, 0.09]], index=["A", "B"], columns=["A", "B"])
    with pytest.raises(ValueError):
        O.max_sharpe_weights(mu, cov, risk_free_rate=0.10, allow_short=True)
