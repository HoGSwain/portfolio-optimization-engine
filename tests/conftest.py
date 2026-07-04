import numpy as np
import pandas as pd
import pytest


@pytest.fixture(autouse=True)
def isolate_output_dirs(tmp_path, monkeypatch):
    """Redirect every output directory — for poe AND its pae + fmde dependencies
    (both invoked by run_optimization) — to a per-test temp dir, so no test
    writes into the real repo. Relies on fmde/pae/poe all resolving SETTINGS
    dirs at call time."""
    import fmde.config as fmde_config
    import pae.config as pae_config

    import poe.config as poe_config

    dir_attrs = (
        "raw_dir",
        "cleaned_dir",
        "processed_dir",
        "sample_dir",
        "metadata_dir",
        "reports_dir",
    )
    for name, settings in (
        ("poe", poe_config.SETTINGS),
        ("pae", pae_config.SETTINGS),
        ("fmde", fmde_config.SETTINGS),
    ):
        for attr in dir_attrs:
            target = tmp_path / name / attr.replace("_dir", "")
            target.mkdir(parents=True, exist_ok=True)
            monkeypatch.setattr(settings, attr, target)


@pytest.fixture
def two_assets():
    """Two uncorrelated assets: μ = [0.10, 0.15], σ² = [0.04, 0.09]."""
    mu = pd.Series([0.10, 0.15], index=["A", "B"])
    cov = pd.DataFrame([[0.04, 0.0], [0.0, 0.09]], index=["A", "B"], columns=["A", "B"])
    return mu, cov


@pytest.fixture
def three_assets():
    mu = pd.Series([0.08, 0.12, 0.15], index=["A", "B", "C"])
    cov = pd.DataFrame(np.diag([0.03, 0.05, 0.09]), index=["A", "B", "C"], columns=["A", "B", "C"])
    return mu, cov
