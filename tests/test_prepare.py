import numpy as np
import pandas as pd

from nhanes_design.prepare import diabetes, hypertension


def s(*v):
    return pd.Series(v, dtype=float)


def test_hypertension_rules():
    sbp, dbp, med = s(150, 120, 120, np.nan, np.nan), s(80, 95, 70, np.nan, np.nan), s(2, np.nan, np.nan, np.nan, 1)
    out = hypertension(sbp, dbp, med)
    assert out.tolist()[:3] == [1.0, 1.0, 0.0]
    assert np.isnan(out[3])          # no reading, no medicine: unknown
    assert out[4] == 1.0             # no reading but on medicine: yes


def test_hypertension_boundary_is_140_over_90():
    out = hypertension(s(139.9, 140, 100), s(89.9, 80, 90), s(np.nan, np.nan, np.nan))
    assert out.tolist() == [0.0, 1.0, 1.0]


def test_diabetes_rules():
    told = s(1, 2, 3, 2, np.nan, 7)
    a1c = s(5.0, 6.5, 6.4, 5.5, np.nan, np.nan)
    out = diabetes(told, a1c)
    assert out.tolist()[:4] == [1.0, 1.0, 0.0, 0.0]
    assert np.isnan(out[4]) and np.isnan(out[5])


def test_diabetes_uses_the_blood_test_when_the_answer_is_missing():
    assert diabetes(s(np.nan), s(7.0)).tolist() == [1.0]
