import json

import pandas as pd

from poe.storage.manager import save_all


def _frames():
    weights = pd.DataFrame(
        [
            {
                "portfolio": "minimum_variance",
                "expected_return": 0.10,
                "volatility": 0.20,
                "sharpe": 0.5,
                "w_A": 0.6,
                "w_B": 0.4,
            }
        ]
    )
    frontier = pd.DataFrame(
        [
            {
                "target_return": 0.10,
                "return": 0.10,
                "volatility": 0.20,
                "sharpe": 0.5,
                "w_A": 1.0,
                "w_B": 0.0,
            }
        ]
    )
    return weights, frontier


def test_save_all_creates_files():
    weights, frontier = _frames()
    paths = save_all(weights, frontier, ["A", "B"], "synthetic", 0.02, False)
    assert paths["weights_csv"].exists()
    assert paths["frontier_csv"].exists()
    assert paths["metadata"].exists()


def test_metadata_contents():
    weights, frontier = _frames()
    paths = save_all(weights, frontier, ["A", "B"], "synthetic", 0.02, True)
    meta = json.loads(paths["metadata"].read_text())
    assert meta["weights_checksum_md5"]
    assert meta["frontier_checksum_md5"]
    assert meta["allow_short"] is True
    assert meta["tickers"] == ["A", "B"]
    assert meta["optimization_version"]
