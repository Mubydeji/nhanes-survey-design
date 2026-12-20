"""Make the three output tables.

    python -m nhanes_design.run
"""
import hashlib
from pathlib import Path

import pandas as pd

from .prepare import AGE_LABELS, build
from .survey import prevalence

OUT = Path(__file__).resolve().parents[2] / "outputs"
OUTCOMES = {"hypertension": "High blood pressure", "diabetes": "Diabetes"}


def table(df, by=None):
    rows = []
    if by is None:
        groups = [("All adults", None)]
    elif by == "age_group":
        groups = [(g, df[by] == g) for g in AGE_LABELS]
    else:
        groups = [(g, df[by] == g) for g in sorted(df[by].dropna().unique())]
    for label, domain in groups:
        for col, name in OUTCOMES.items():
            r = prevalence(df, col, domain=domain)
            rows.append({
                "group": label, "outcome": name, "n": r["n"],
                "percent": round(r["est"] * 100, 2), "se": round(r["se"] * 100, 2),
                "ci_low": round(r["ci_low"] * 100, 2), "ci_high": round(r["ci_high"] * 100, 2),
                "deff": round(r["deff"], 2),
            })
    return pd.DataFrame(rows)


def write_all(raw=None, out=OUT):
    df = build(raw) if raw else build()
    out = Path(out)
    out.mkdir(exist_ok=True)
    files = {
        "prevalence_overall.csv": table(df),
        "prevalence_by_sex.csv": table(df, "sex"),
        "prevalence_by_age_group.csv": table(df, "age_group"),
    }
    for name, t in files.items():
        t.to_csv(out / name, index=False, lineterminator="\n")
    lines = [f"{hashlib.sha256((out / n).read_bytes()).hexdigest()}  {n}" for n in files]
    (out / "CHECKSUMS.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return files


if __name__ == "__main__":
    write_all()
    print("Wrote outputs/")
