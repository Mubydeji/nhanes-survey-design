"""Build the analysis table from the NHANES 2017 to 2018 files (cycle J)."""
from pathlib import Path

import numpy as np
import pandas as pd

FILES = ["DEMO_J", "BPX_J", "BPQ_J", "DIQ_J", "GHB_J"]
URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/{name}.xpt"
RAW = Path(__file__).resolve().parents[2] / "data" / "raw"

AGE_BINS = [18, 40, 60, 200]
AGE_LABELS = ["18 to 39", "40 to 59", "60 and over"]


def read(name, raw=RAW):
    return pd.read_sas(Path(raw) / f"{name}.xpt", format="xport")


def hypertension(sbp_mean, dbp_mean, on_medicine):
    """Raised blood pressure (140/90 or higher) or taking medicine for it. NaN when unknown."""
    high = (sbp_mean >= 140) | (dbp_mean >= 90)
    known = sbp_mean.notna() | dbp_mean.notna()
    taking = on_medicine == 1
    out = pd.Series(np.nan, index=sbp_mean.index)
    out[known] = high[known].astype(float)
    out[taking] = 1.0
    return out


def diabetes(told_by_doctor, hba1c):
    """Told by a doctor (code 1), or HbA1c of 6.5 or more. NaN when both unknown."""
    told = told_by_doctor.map({1.0: 1.0, 2.0: 0.0, 3.0: 0.0})
    lab = (hba1c >= 6.5).astype(float).where(hba1c.notna())
    out = pd.concat([told, lab], axis=1).max(axis=1, skipna=True)
    out[told.isna() & lab.isna()] = np.nan
    return out


def build(raw=RAW):
    demo, bpx, bpq, diq, ghb = (read(n, raw) for n in FILES)
    df = demo[["SEQN", "RIAGENDR", "RIDAGEYR", "RIDSTATR", "WTMEC2YR", "SDMVSTRA", "SDMVPSU"]]
    for part in (bpx, bpq, diq, ghb):
        df = df.merge(part, on="SEQN", how="left")
    df = df[(df["RIDAGEYR"] >= 18) & (df["RIDSTATR"] == 2) & (df["WTMEC2YR"] > 0)].copy()
    sbp = df[["BPXSY1", "BPXSY2", "BPXSY3"]].mean(axis=1)
    dbp = df[["BPXDI1", "BPXDI2", "BPXDI3"]].mean(axis=1)
    out = pd.DataFrame({
        "seqn": df["SEQN"].astype(int),
        "sex": df["RIAGENDR"].map({1.0: "Male", 2.0: "Female"}),
        "age": df["RIDAGEYR"],
        "age_group": pd.cut(df["RIDAGEYR"], AGE_BINS, labels=AGE_LABELS, right=False),
        "weight": df["WTMEC2YR"],
        "strata": df["SDMVSTRA"].astype(int),
        "psu": df["SDMVPSU"].astype(int),
        "hypertension": hypertension(sbp, dbp, df["BPQ050A"]),
        "diabetes": diabetes(df["DIQ010"], df["LBXGH"]),
    })
    return out.reset_index(drop=True)
