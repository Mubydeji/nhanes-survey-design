"""Checks on the real NHANES files that are stored in data/raw."""
import hashlib
import subprocess
import sys
from pathlib import Path

import pytest

from nhanes_design.prepare import build
from nhanes_design.run import OUTCOMES, write_all
from nhanes_design.survey import (
    prevalence,
    prevalence_jackknife_se,
    prevalence_weighted_regression,
)

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def adults():
    return build()


def test_raw_files_match_their_checksums():
    done = subprocess.run([  # noqa: S603 (fixed arguments, no user input)sys.executable, str(ROOT / "scripts" / "fetch_data.py"), "--verify"],
                          capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_sample_has_the_known_design(adults):
    assert adults["age"].min() >= 18
    assert len(adults) == 5533                      # examined adults, 2017 to 2018
    assert adults["strata"].nunique() == 15
    assert (adults.groupby("strata")["psu"].nunique() == 2).all()
    assert prevalence(adults, "diabetes")["df"] == 15


def test_outcome_codes_are_zero_or_one(adults):
    for col in OUTCOMES:
        assert set(adults[col].dropna().unique()) <= {0.0, 1.0}


@pytest.mark.parametrize("outcome", list(OUTCOMES))
def test_point_estimate_matches_a_second_calculation_within_0_001(adults, outcome):
    a = prevalence(adults, outcome)["est"]
    b = prevalence_weighted_regression(adults, outcome)
    assert abs(a - b) < 0.001


@pytest.mark.parametrize("outcome", list(OUTCOMES))
def test_standard_error_is_close_to_the_jackknife(adults, outcome):
    lin = prevalence(adults, outcome)["se"]
    jk = prevalence_jackknife_se(adults, outcome)
    assert lin == pytest.approx(jk, rel=0.10)


def test_stored_outputs_match_a_fresh_run(tmp_path, adults):
    write_all(out=tmp_path)
    stored = (ROOT / "outputs" / "CHECKSUMS.sha256").read_text().split("\n")
    fresh = (tmp_path / "CHECKSUMS.sha256").read_text().split("\n")
    assert stored == fresh
    for line in stored:
        if line:
            digest, name = line.split("  ")
            assert hashlib.sha256((ROOT / "outputs" / name).read_bytes()).hexdigest() == digest
