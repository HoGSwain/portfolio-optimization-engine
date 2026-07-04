import numpy as np
import pandas as pd
import pytest

from poe.optimize import optimizer as O


def test_portfolio_return(two_assets):
    mu, _ = two_assets
    assert O.portfolio_return([0.5, 0.5], mu) == pytest.approx(0.125)


def test_portfolio_variance(two_assets):
    _, cov = two_assets
    # 0.25*0.04 + 0.25*0.09 = 0.0325
    assert O.portfolio_variance([0.5, 0.5], cov) == pytest.approx(0.0325)


def test_portfolio_volatility(two_assets):
    _, cov = two_assets
    assert O.portfolio_volatility([0.5, 0.5], cov) == pytest.approx(np.sqrt(0.0325), abs=1e-9)


def test_portfolio_sharpe(two_assets):
    mu, cov = two_assets
    assert O.portfolio_sharpe([0.5, 0.5], mu, cov, 0.0) == pytest.approx(0.125 / np.sqrt(0.0325))


def test_portfolio_sharpe_zero_volatility_is_nan():
    cov = pd.DataFrame([[0.0, 0.0], [0.0, 0.0]], index=["A", "B"], columns=["A", "B"])
    assert np.isnan(O.portfolio_sharpe([0.5, 0.5], [0.1, 0.1], cov, 0.0))
