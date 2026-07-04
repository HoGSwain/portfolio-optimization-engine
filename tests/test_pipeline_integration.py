import pytest

from poe.pipeline import run_optimization

_KW = dict(start="2022-01-01", end="2022-12-31", source="synthetic")


def test_run_optimization_end_to_end():
    r = run_optimization(["AAA", "BBB", "CCC"], **_KW)
    assert {p.name for p in r.portfolios} == {"minimum_variance", "maximum_sharpe", "equal_weight"}
    assert len(r.frontier) == 25
    assert r.storage_paths["weights_csv"].exists()
    assert r.storage_paths["frontier_csv"].exists()
    assert r.storage_paths["metadata"].exists()
    assert r.report_path.exists()
    assert "Portfolio Optimization Report" in r.report_path.read_text(encoding="utf-8")


def test_ex_ante_equals_ex_post_identity():
    # portfolio_volatility(w) == pae.annualized_volatility(returns @ w); same for return
    r = run_optimization(["AAA", "BBB", "CCC"], **_KW)
    for p in r.portfolios:
        rz = r.realized[p.name]
        assert p.expected_return == pytest.approx(rz.annualized_return, abs=1e-9)
        assert p.volatility == pytest.approx(rz.annualized_volatility, abs=1e-9)


def test_min_variance_is_the_lowest_vol_portfolio():
    r = run_optimization(["AAA", "BBB", "CCC"], **_KW)
    by_name = {p.name: p for p in r.portfolios}
    mv_vol = by_name["minimum_variance"].volatility
    assert mv_vol <= by_name["equal_weight"].volatility + 1e-9
    assert mv_vol <= by_name["maximum_sharpe"].volatility + 1e-9


def test_rejects_single_ticker():
    with pytest.raises(ValueError):
        run_optimization(["AAA"], **_KW)


def test_allow_short_path_runs():
    # Use an up-trending multi-year window so the closed-form tangency is
    # defined (1ᵀΣ⁻¹(μ−rf) > 0). On down markets it is legitimately undefined
    # and max_sharpe_weights(allow_short=True) raises (see test_max_sharpe.py).
    r = run_optimization(
        ["AAPL", "MSFT", "GOOG"],
        start="2020-01-01",
        end="2024-12-31",
        source="synthetic",
        allow_short=True,
    )
    assert r.allow_short is True
    for p in r.portfolios:
        assert p.weights.sum() == pytest.approx(1.0)
