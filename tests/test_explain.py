from poe.explain import Explanation
from poe.pipeline import run_optimization

_KW = dict(start="2022-01-01", end="2022-12-31", source="synthetic")


def test_explanation_exposed_on_result():
    r = run_optimization(["AAA", "BBB", "CCC"], **_KW)
    exp = r.explanation
    assert isinstance(exp, Explanation)
    assert exp.findings and exp.limitations
    text = " ".join(exp.findings).lower()
    assert "minimum-variance" in text and "diversification" in text


def test_explanation_is_honest_about_estimation_and_synthetic():
    exp = run_optimization(["AAA", "BBB", "CCC"], **_KW).explanation
    lims = " ".join(exp.limitations).lower()
    assert "sensitive to the expected-return" in lims  # mean-variance caveat
    assert "synthetic" in lims
    assert "not forecasts" in lims
    assert "does not execute trades" in lims  # human oversight


def test_report_includes_explanation_sections():
    r = run_optimization(["AAA", "BBB", "CCC"], **_KW)
    text = r.report_path.read_text(encoding="utf-8")
    assert "## Explanation" in text and "## Limitations & assumptions" in text


def test_explanation_is_deterministic():
    a = run_optimization(["AAA", "BBB", "CCC"], **_KW).explanation
    b = run_optimization(["AAA", "BBB", "CCC"], **_KW).explanation
    assert a.findings == b.findings and a.limitations == b.limitations
