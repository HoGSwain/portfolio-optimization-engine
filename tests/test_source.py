import numpy as np

from poe.source.returns_source import annualized_moments, get_returns

_KW = dict(start="2022-01-01", end="2022-12-31", source="synthetic")


def test_get_returns_is_aligned_and_clean():
    frame = get_returns(["AAA", "BBB", "CCC"], **_KW)
    assert list(frame.columns) == ["AAA", "BBB", "CCC"]
    assert not frame.isna().any().any()
    assert len(frame) > 200


def test_annualized_moments_shapes_and_invertibility():
    frame = get_returns(["AAA", "BBB"], **_KW)
    mu, cov = annualized_moments(frame, 252)
    assert list(mu.index) == ["AAA", "BBB"]
    assert cov.shape == (2, 2)
    assert np.isfinite(np.linalg.inv(cov.to_numpy())).all()
