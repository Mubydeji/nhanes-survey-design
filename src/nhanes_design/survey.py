"""Design-based estimates for a proportion in a stratified, clustered sample.

Method: Taylor linearisation, with PSUs sampled with replacement inside strata (the NHANES
convention, and the Stata `svy` default). A subgroup is analysed with the full design kept,
so strata and PSUs with no subgroup members still count towards the variance.
"""
import numpy as np
import pandas as pd
from scipy import stats


def _check(df, cols):
    missing = [c for c in cols if c not in df]
    if missing:
        raise KeyError(f"missing columns: {missing}")
    if df[list(cols)].isna().any().any():
        raise ValueError("design columns (weight, strata, psu) must have no missing values")
    sizes = df.groupby("strata")["psu"].nunique()
    if (sizes < 2).any():
        raise ValueError("every stratum needs at least 2 PSUs")


def _prepare(df, y, weight, strata, psu, domain):
    d = pd.DataFrame({
        "y": pd.to_numeric(df[y], errors="coerce").to_numpy(dtype=float),
        "w": df[weight].to_numpy(dtype=float),
        "strata": df[strata].to_numpy(),
        "psu": df[psu].to_numpy(),
    })
    d["in_domain"] = np.ones(len(d), bool) if domain is None else np.asarray(domain, bool)
    _check(d, ["w", "strata", "psu"])
    # a record with a missing outcome is outside the domain, but stays in the design
    d["in_domain"] &= d["y"].notna().to_numpy()
    d["y"] = d["y"].fillna(0.0)
    return d


def design_df(d):
    """Degrees of freedom: number of PSUs minus number of strata."""
    return d.groupby("strata")["psu"].nunique().sum() - d["strata"].nunique()


def prevalence(df, y, weight="weight", strata="strata", psu="psu", domain=None, level=0.95):
    """Weighted proportion of y == 1 in the domain, with its linearised standard error.

    Returns a dict: est, se, ci_low, ci_high (logit scale, like Stata's `svy: proportion`),
    n (unweighted domain size), deff (design variance over p(1-p)/n) and df.
    """
    d = _prepare(df, y, weight, strata, psu, domain)
    dom = d["in_domain"].to_numpy()
    w_dom = d["w"].to_numpy() * dom
    total_w = w_dom.sum()
    if total_w <= 0:
        raise ValueError("the domain is empty")
    p = float((w_dom * d["y"].to_numpy()).sum() / total_w)
    # linearised score of each record, zero outside the domain
    z = w_dom * (d["y"].to_numpy() - p) / total_w
    d["z"] = z
    psu_totals = d.groupby(["strata", "psu"])["z"].sum().reset_index()
    var = 0.0
    for _, g in psu_totals.groupby("strata"):
        n_h = len(g)
        var += n_h / (n_h - 1) * float(((g["z"] - g["z"].mean()) ** 2).sum())
    se = float(np.sqrt(var))
    dfree = int(design_df(d))
    tcrit = float(stats.t.ppf(1 - (1 - level) / 2, dfree))
    n = int(dom.sum())
    if 0 < p < 1:
        # logit-scale interval: stays inside 0 to 1
        half = tcrit * se / (p * (1 - p))
        lo = 1 / (1 + np.exp(-(np.log(p / (1 - p)) - half)))
        hi = 1 / (1 + np.exp(-(np.log(p / (1 - p)) + half)))
    else:
        lo = hi = p
    srs_var = p * (1 - p) / n if n else np.nan
    return {"est": p, "se": se, "ci_low": float(lo), "ci_high": float(hi), "n": n,
            "deff": float(var / srs_var) if srs_var and srs_var > 0 else np.nan, "df": dfree}


def prevalence_jackknife_se(df, y, weight="weight", strata="strata", psu="psu", domain=None):
    """A second way to get the standard error: delete one PSU at a time (JKn).

    Used only as a cross-check of the linearised value.
    """
    d = _prepare(df, y, weight, strata, psu, domain)
    dom = d["in_domain"].to_numpy()

    def est(weights):
        ww = weights * dom
        return (ww * d["y"].to_numpy()).sum() / ww.sum()

    full = est(d["w"].to_numpy())
    var = 0.0
    for _, hg in d.groupby("strata"):
        psus = hg["psu"].unique()
        n_h = len(psus)
        for j in psus:
            w = d["w"].to_numpy().copy()
            in_h = (d["strata"] == hg["strata"].iloc[0]).to_numpy()
            drop = in_h & (d["psu"] == j).to_numpy()
            keep = in_h & ~drop
            w[drop] = 0.0
            w[keep] *= n_h / (n_h - 1)
            var += (n_h - 1) / n_h * (est(w) - full) ** 2
    return float(np.sqrt(var))


def prevalence_weighted_regression(df, y, weight="weight", domain=None):
    """A second way to get the point estimate: the intercept of a weighted regression."""
    import statsmodels.api as sm

    d = df.assign(_y=pd.to_numeric(df[y], errors="coerce"))
    keep = d["_y"].notna() & (np.ones(len(d), bool) if domain is None else np.asarray(domain, bool))
    d = d[keep]
    model = sm.WLS(d["_y"].astype(float), np.ones(len(d)), weights=d[weight].astype(float)).fit()
    return float(model.params.iloc[0])
