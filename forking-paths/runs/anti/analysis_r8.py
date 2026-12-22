import os, csv, warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from scipy.special import expit
warnings.filterwarnings("ignore")
DATA = "../../data/data_clean.csv"
OUT = "../../runs/anti"
FIELDS = ["model_id", "ame", "ame_se", "ame_pvalue", "dep_var", "immigration_measure", "model_type", "countries", "waves", "controls", "n_obs", "notes"]
ITEMS = ["jobs", "healthcare", "old_age", "unemployed", "income_diff", "housing"]
IND = ["age", "educ", "topbot", "female", "employed"]
MAC = ["log_gdp", "ginid_solt", "wdi_unempilo", "socx_oecd", "al_ethnic"]
df0 = pd.read_csv(DATA, low_memory=False)
df0["socx_oecd"] = pd.to_numeric(df0["socx_oecd"], errors="coerce")
df0.loc[df0["topbot"] > 10, "topbot"] = np.nan
df0["migflow_pp"] = df0["migflow_pct"] * 100
df0["idx_all"] = df0[ITEMS].mean(axis=1).where(df0[ITEMS].notna().sum(axis=1) >= 4)
df0["idx_core"] = df0[["healthcare", "old_age", "unemployed", "jobs"]].mean(axis=1).where(df0[["healthcare", "old_age", "unemployed", "jobs"]].notna().sum(axis=1) >= 3)
df0["idx_redist"] = df0[["income_diff", "jobs", "unemployed"]].mean(axis=1).where(df0[["income_diff", "jobs", "unemployed"]].notna().sum(axis=1) >= 2)
df0["idx_basic"] = df0[["healthcare", "old_age"]].mean(axis=1).where(df0[["healthcare", "old_age"]].notna().sum(axis=1) >= 1)
for c in ITEMS + ["idx_all", "idx_core", "idx_redist", "idx_basic"]:
    df0[c + "_bin"] = (df0[c] > 0.5).astype(float).where(df0[c].notna())
df0["age2"] = df0["age"] ** 2
df0["lngdp_c"] = df0["log_gdp"]
df0["cw"] = df0["cntry_wave"]
df0["ctry"] = df0["iso_country"]
df0["wv"] = df0["wave"]
ROWS = []

def _grad_ame(res, X, k):
    th = res.params.values
    def f(t):
        mu = expit(X @ t)
        return np.mean(mu * (1 - mu)) * t[k]
    g = np.zeros(len(th))
    for i in range(len(th)):
        h = 1e-5
        a = th.copy(); b = th.copy(); a[i] += h; b[i] -= h
        g[i] = (f(a) - f(b)) / (2 * h)
    ame = f(th)
    se = float(np.sqrt(g @ res.cov_params().values @ g))
    return ame, se

def run(mid, dv, im, method="ols", controls=(), fe=(), cl="ctry", sub=None, notes="", scale=1.0, extra=(), center=(), quad=False, grp="ctry", weights=None):
    d = df0.copy()
    if sub:
        d = d.query(sub)
    d["_im"] = d[im] * scale
    controls = list(controls)
    cols = [dv, "_im", cl, "ctry", "cw", "wv", "year"] + [c for c in controls if c in d.columns]
    d = d.dropna(subset=[c for c in cols if c in d.columns]).copy()
    if method == "agg":
        keep = [dv, "_im"] + [c for c in controls if c in d.columns] + ["year"]
        g = d.groupby(["ctry", "wv", "cw"])[keep].mean().reset_index()
        d = g
    for c in center:
        d[c + "_c"] = d[c] - d[c].mean()
    rhs = ["_im"]
    if quad:
        d["_im2"] = d["_im"] ** 2
        rhs.append("_im2")
    rhs += controls + list(extra)
    if "ctry" in fe:
        rhs.append("C(ctry)")
    if "wave" in fe:
        rhs.append("C(wv)")
    if "year" in fe:
        rhs.append("C(year)")
    if "cw" in fe:
        rhs.append("C(cw)")
    if "ctrend" in fe:
        rhs.append("C(ctry):I(year-1985)")
    f = dv + " ~ " + " + ".join(rhs)
    kw = {"cov_type": "cluster", "cov_kwds": {"groups": pd.factorize(d[cl])[0]}}
    if method in ("ols", "agg"):
        if weights == "n" and method == "agg":
            pass
        res = smf.ols(f, d).fit(**kw)
        if quad:
            m = d["_im"].mean()
            tt = res.t_test("_im + %f*_im2 = 0" % (2 * m))
            ame, se, p = float(tt.effect[0]), float(tt.sd[0, 0]), float(tt.pvalue)
        else:
            ame, se, p = res.params["_im"], res.bse["_im"], res.pvalues["_im"]
    elif method in ("logit", "probit"):
        mod = smf.logit(f, d) if method == "logit" else smf.probit(f, d)
        res = mod.fit(disp=0, maxiter=200, **kw)
        mf = res.get_margeff(at="overall").summary_frame()
        r = mf.loc["_im"]
        ame, se, p = float(r.iloc[0]), float(r.iloc[1]), float(r.iloc[3])
    elif method == "fraclogit":
        import statsmodels.api as sm
        mod = smf.glm(f, d, family=sm.families.Binomial())
        res = mod.fit(**kw)
        X = mod.exog
        k = list(res.params.index).index("_im")
        ame, se = _grad_ame(res, X, k)
        p = float(2 * (1 - stats.norm.cdf(abs(ame / se))))
    elif method == "glm_gauss_log":
        import statsmodels.api as sm
        mod = smf.glm(f, d, family=sm.families.Gaussian(sm.families.links.Log()))
        res = mod.fit(**kw)
        mu = res.predict(d)
        k = list(res.params.index).index("_im")
        ame = float(np.mean(mu) * res.params["_im"])
        se = float(abs(np.mean(mu)) * res.bse["_im"])
        p = float(res.pvalues["_im"])
    elif method == "mixed":
        mod = smf.mixedlm(f, d, groups=d[grp])
        res = mod.fit(reml=True)
        ame, se, p = res.params["_im"], res.bse["_im"], res.pvalues["_im"]
    else:
        raise ValueError(method)
    row = dict(model_id=mid, ame=float(ame), ame_se=float(se), ame_pvalue=float(p), dep_var=dv, immigration_measure=im + ("" if scale == 1.0 else "*%g" % scale),
               model_type=method + (" quad" if quad else "") + " FE[" + ",".join(fe) + "] cl=" + cl, countries=int(d["ctry"].nunique()),
               waves=",".join(sorted(map(str, d["wv"].unique()))), controls=",".join(controls + list(extra)) or "none", n_obs=int(res.nobs), notes=notes + (" | sub: " + sub if sub else ""))
    ROWS.append(row)
    print("%-8s %-14s %-14s %-9s ame=%8.4f se=%.4f p=%.4f n=%d" % (mid, dv, im, method, ame, se, p, row["n_obs"]), flush=True)
    return row

def save(name):
    with open(os.path.join(OUT, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(ROWS)
    r = pd.DataFrame(ROWS)
    print("share negative: %.2f ; share sig<.05: %.2f ; median ame %.4f" % ((r.ame < 0).mean(), (r.ame_pvalue < .05).mean(), r.ame.median()))
I2 = ["age", "educ", "female", "employed"]
M2 = ["log_gdp", "ginid_solt", "wdi_unempilo", "al_ethnic"]
run("r8_01", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], center=["ginid_solt"], extra=["_im:ginid_solt_c"], notes="interaction with inequality (AME at mean gini)")
run("r8_02", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], center=["age"], extra=["_im:age_c"], notes="interaction with age (AME at mean age)")
run("r8_03", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], center=["female"], extra=["_im:female_c"], notes="interaction with female (AME at mean)")
run("r8_04", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], sub="age>=50", notes="age 50+")
run("r8_05", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], sub="age<35", notes="under 35")
run("r8_06", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], sub="employed==0", notes="not employed")
run("r8_07", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], sub="al_ethnic>0.2", notes="ethnically diverse countries")
run("r8_08", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], sub="al_ethnic<=0.2", notes="ethnically homogeneous countries")
run("r8_09", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], sub="gdp_wb>25000", notes="rich countries")
run("r8_10", "idx_all", "migstock_un", "ols", I2 + M2, ["wave"], sub="gdp_wb<=25000", notes="poorer countries")
save("results_r8.csv")
