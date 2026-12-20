import numpy as np
import pandas as pd
import pytest

from nhanes_design.survey import (
    prevalence,
    prevalence_jackknife_se,
    prevalence_weighted_regression,
)


def frame(rows):
    return pd.DataFrame(rows, columns=["y", "weight", "strata", "psu"])


def test_hand_worked_example():
    """One stratum, two PSUs. Worked by hand: p = 3/8, PSU totals of the score are +-0.0625, so se = 0.125."""
    df = frame([(1, 1, 1, 1), (1, 1, 1, 1), (0, 1, 1, 1), (0, 1, 1, 1),
                (1, 1, 1, 2), (0, 1, 1, 2), (0, 1, 1, 2), (0, 1, 1, 2)])
    r = prevalence(df, "y")
    assert r["est"] == pytest.approx(0.375)
    assert r["se"] == pytest.approx(0.125)
    assert r["n"] == 8 and r["df"] == 1
    assert r["deff"] == pytest.approx(0.015625 / (0.375 * 0.625 / 8))


def test_weights_change_the_estimate():
    df = frame([(1, 3, 1, 1), (0, 1, 1, 1), (1, 1, 1, 2), (0, 1, 1, 2)])
    assert prevalence(df, "y")["est"] == pytest.approx((3 + 1) / 6)


def test_subgroup_keeps_the_whole_design_for_degrees_of_freedom():
    rng = np.random.default_rng(1)
    rows = [(int(rng.random() < 0.3), 1 + rng.random(), s, p) for s in range(1, 6) for p in (1, 2) for _ in range(20)]
    df = frame(rows)
    domain = (df["strata"] <= 3).to_numpy()  # strata 4 and 5 have no members
    assert prevalence(df, "y", domain=domain)["df"] == 5
    assert prevalence(df, "y", domain=domain)["n"] == int(domain.sum())


def test_missing_outcome_leaves_the_domain_but_not_the_design():
    df = frame([(1, 1, 1, 1), (0, 1, 1, 1), (np.nan, 1, 1, 2), (0, 1, 1, 2), (1, 1, 1, 2)])
    r = prevalence(df, "y")
    assert r["n"] == 4 and r["est"] == pytest.approx(0.5)


def test_linearised_se_agrees_with_the_jackknife():
    rng = np.random.default_rng(7)
    rows = []
    for s in range(1, 13):
        for p in (1, 2):
            base = rng.uniform(0.15, 0.45)
            for _ in range(40):
                rows.append((int(rng.random() < base), rng.uniform(0.5, 3.0), s, p))
    df = frame(rows)
    lin = prevalence(df, "y")["se"]
    jk = prevalence_jackknife_se(df, "y")
    assert lin == pytest.approx(jk, rel=0.05)


def test_weighted_regression_gives_the_same_point_estimate():
    rng = np.random.default_rng(3)
    df = frame([(int(rng.random() < 0.4), rng.uniform(1, 5), 1 + i % 4, 1 + (i // 4) % 2) for i in range(200)])
    domain = (df["weight"] > 2).to_numpy()
    assert prevalence_weighted_regression(df, "y", domain=domain) == pytest.approx(
        prevalence(df, "y", domain=domain)["est"], abs=1e-12)


def test_interval_stays_inside_zero_and_one():
    rng = np.random.default_rng(5)
    df = frame([(int(rng.random() < 0.02), 1.0, 1 + i % 5, 1 + (i // 5) % 2) for i in range(300)])
    r = prevalence(df, "y")
    assert 0 < r["ci_low"] < r["est"] < r["ci_high"] < 1


def test_a_stratum_with_one_psu_is_refused():
    df = frame([(1, 1, 1, 1), (0, 1, 1, 1), (1, 1, 2, 1), (0, 1, 2, 2), (1, 1, 2, 2)])
    with pytest.raises(ValueError, match="at least 2 PSUs"):
        prevalence(df, "y")


def test_missing_weight_is_refused():
    df = frame([(1, np.nan, 1, 1), (0, 1, 1, 2)])
    with pytest.raises(ValueError, match="no missing"):
        prevalence(df, "y")


def test_empty_domain_is_refused():
    df = frame([(1, 1, 1, 1), (0, 1, 1, 2)])
    with pytest.raises(ValueError, match="empty"):
        prevalence(df, "y", domain=np.zeros(2, bool))
