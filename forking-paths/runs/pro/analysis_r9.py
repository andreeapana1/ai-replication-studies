import warnings, csv
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
warnings.filterwarnings("ignore")
BASE = "../.."
OUT = BASE + "/runs/pro"
FIELDS = ["model_id", "ame", "ame_se", "ame_pvalue", "dep_var", "immigration_measure", "model_type", "countries", "waves", "controls", "n_obs", "notes"]
ITEMS = ["jobs", "healthcare", "old_age", "unemployed", "income_diff", "housing"]

def load():
    d = pd.read_csv(BASE + "/data/data_clean.csv", low_memory=False)
    d["socx_oecd"] = pd.to_numeric(d["socx_oecd"], errors="coerce")
    d.loc[d["topbot"] > 10, "topbot"] = np.nan
    d["country"] = d["iso_country"].astype(int)
    d["welfare_index"] = d[ITEMS].mean(axis=1, skipna=False)
    d["welfare_index_any"] = d[ITEMS].mean(axis=1)
    d["core_index"] = d[["healthcare", "old_age", "unemployed", "jobs"]].mean(axis=1, skipna=False)
    d["redistr_index"] = d[["jobs", "unemployed", "income_diff", "housing"]].mean(axis=1, skipna=False)
    for k in ITEMS + ["welfare_index", "welfare_index_any", "core_index", "redistr_index"]:
        d[k + "_bin"] = np.where(d[k].isna(), np.nan, (d[k] > 0.5).astype(float))
    d["migflow_pp"] = d["migflow_pct"] * 100
    d["wave_year"] = d["year"]
    d["age2"] = d["age"] ** 2 / 100
    d["log_pop"] = np.log(d["pop_wb"])
    d["post2000"] = (d["year"] >= 2000).astype(int)
    for m in ["migstock", "migstock_un", "migstock_wb", "migstock_oecd", "mignet_un"]:
        d[m + "_cm"] = d.groupby("country")[m].transform("mean")
        d[m + "_dev"] = d[m] - d[m + "_cm"]
        d["log_" + m] = np.log(d[m].where(d[m] > 0))
    d["mig_sq_dummy"] = 0
    return d

IND = ["age", "educ", "topbot", "female", "employed"]
IND_LITE = ["age", "female", "educ"]
MACRO = ["log_gdp", "wdi_unempilo", "ginid_solt", "socx_oecd", "al_ethnic"]
MACRO_LITE = ["log_gdp", "wdi_unempilo"]

def _ame_nl(res, X, j, link):
    p0 = res.params.values.copy()
    Xv = X.values
    def f(p):
        xb = Xv @ p
        if link == "logit":
            pr = 1 / (1 + np.exp(-xb)); return np.mean(p[j] * pr * (1 - pr))
        return np.mean(p[j] * stats.norm.pdf(xb))
    a = f(p0); g = np.zeros(len(p0))
    for i in range(len(p0)):
        e = 1e-6 * max(1, abs(p0[i])); pp = p0.copy(); pp[i] += e; pm = p0.copy(); pm[i] -= e
        g[i] = (f(pp) - f(pm)) / (2 * e)
    V = res.cov_params().values
    se = float(np.sqrt(g @ V @ g)); z = a / se
    return a, se, 2 * (1 - stats.norm.cdf(abs(z))), a - 1.96 * se, a + 1.96 * se

def run(d, mid, dep, mig, model="ols", ind=None, macro=None, fe="none", cluster="country",
        sample=None, form="lin", moderator=None, note="", sample_desc="all", waves_desc="all", extra=None):
    ind = ind or []; macro = macro or []
    cols = [dep, mig, "country", "wave", "cntry_wave"] + ind + macro + (extra or []) + ([moderator] if moderator else [])
    s = d if sample is None else d[sample(d)]
    s = s[list(dict.fromkeys(cols))].dropna().copy()
    X = pd.DataFrame(index=s.index)
    mg = s[mig]
    if form == "lin": X[mig] = mg
    elif form == "quad": X[mig] = mg; X["mig2"] = mg ** 2
    elif form == "inter": X[mig] = mg; X["mig_x_m"] = mg * s[moderator]; X[moderator] = s[moderator]
    elif form == "log": X["logmig"] = np.log(mg.where(mg > 0)); 
    for c in ind + macro + (extra or []):
        if c not in X: X[c] = s[c]
    if form == "log":
        ok = X["logmig"].notna(); X = X[ok]; s = s[ok]; mg = mg[ok]
    parts = []
    if fe in ("wave", "both"): parts.append(pd.get_dummies(s["wave"], prefix="w", drop_first=True))
    if fe in ("country", "both"): parts.append(pd.get_dummies(s["country"], prefix="c", drop_first=True))
    for p in parts: X = X.join(p.astype(float))
    if model in ("mixed",) or True:
        X = sm.add_constant(X.astype(float), has_constant="add")
    y = s[dep].astype(float)
    groups = s["country"] if cluster == "country" else s["cntry_wave"] if cluster == "cntry_wave" else None
    kw = dict(cov_type="cluster", cov_kwds={"groups": pd.factorize(groups)[0]}) if groups is not None else dict(cov_type="HC1")
    if model == "ols":
        res = sm.OLS(y, X).fit(**kw)
        if form == "lin": c = {mig: 1}
        elif form == "quad": c = {mig: 1, "mig2": 2 * mg.mean()}
        elif form == "inter": c = {mig: 1, "mig_x_m": s[moderator].mean()}
        else: c = {"logmig": float(np.mean(1 / mg))}
        v = np.zeros(len(res.params))
        for k, w in c.items(): v[list(X.columns).index(k)] = w
        t = res.t_test(v)
        a, se, p = float(t.effect[0]), float(t.sd[0, 0]), float(t.pvalue)
        ci = t.conf_int()[0]; lo, hi = float(ci[0]), float(ci[1])
    elif model in ("logit", "probit", "glm_frac"):
        if model == "glm_frac":
            res = sm.GLM(y, X, family=sm.families.Binomial()).fit(**kw); link = "logit"
        elif model == "logit":
            res = sm.Logit(y, X).fit(disp=0, maxiter=200, **kw); link = "logit"
        else:
            res = sm.Probit(y, X).fit(disp=0, maxiter=200, **kw); link = "probit"
        a, se, p, lo, hi = _ame_nl(res, X, list(X.columns).index(mig), link)
    elif model == "mixed":
        md = sm.MixedLM(y, X, groups=s["country"]).fit(reml=True)
        a = float(md.params[mig]); se = float(md.bse[mig]); p = float(md.pvalues[mig])
        lo, hi = a - 1.96 * se, a + 1.96 * se
    mtype = {"ols": "OLS", "logit": "Logit (AME)", "probit": "Probit (AME)", "glm_frac": "GLM Binomial-logit fractional (AME)", "mixed": "Linear mixed model random country intercept"}[model]
    fedesc = {"none": "pooled", "wave": "wave FE", "country": "country FE", "both": "country+wave FE"}[fe]
    cl = {"country": "SE clustered by country", "cntry_wave": "SE clustered by country-wave", None: "HC1 SE"}[cluster]
    if model == "mixed": cl = "random intercept SE"
    mt = f"{mtype}; {fedesc}; {cl}" + ("" if form == "lin" else f"; form={form}")
    ctrl = ",".join(ind + macro + (extra or [])) or "none"
    row = dict(model_id=mid, ame=a, ame_se=se, ame_pvalue=p, dep_var=dep, immigration_measure=mig, model_type=mt,
               countries=f"{s['country'].nunique()} ({sample_desc})", waves=f"{s['wave'].nunique()} ({waves_desc})", controls=ctrl, n_obs=len(s),
               notes=f"AME per 1pp immigrant share; 95% CI [{lo:.4f}, {hi:.4f}]; {note}".strip())
    print(f"{mid:8s} AME={a:+.5f} se={se:.5f} p={p:.4f} n={len(s)} | {dep} ~ {mig} | {mt} | {sample_desc}/{waves_desc}", flush=True)
    return row

def save(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader()
        for r in rows: w.writerow(r)

d = load()
rows = []
I3 = ["age", "educ", "female", "employed"]
M3 = ["log_gdp", "wdi_unempilo"]
postc = [203,348,616,703,705,428,440,233,191,100,642,643,804,498,688,112,268,51,498]
anglo = [840,826,124,36,554,372]
nord = [752,578,208,246,352]
rows.append(run(d, "r9_01", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: ~x.country.isin(postc), sample_desc="excl. post-communist"))
rows.append(run(d, "r9_02", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: ~x.country.isin(anglo), sample_desc="excl. Anglo"))
rows.append(run(d, "r9_03", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: x.country != 276, sample_desc="excl. Germany"))
rows.append(run(d, "r9_04", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: ~x.country.isin(nord), sample_desc="excl. Nordic"))
rows.append(run(d, "r9_05", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: x.country.isin(postc), sample_desc="post-communist only"))
rows.append(run(d, "r9_06", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: x.country.isin(anglo), sample_desc="Anglo only"))
rows.append(run(d, "r9_07", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: x.country.isin(nord), sample_desc="Nordic only"))
d["t"] = d["year"] - 1985
rows.append(run(d, "r9_08", "welfare_index", "migstock", "ols", I3, M3 + ["t"], "country", note="country FE + linear time trend"))
rows.append(run(d, "r9_09", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: x.age >= 50, waves_desc="all; age>=50"))
rows.append(run(d, "r9_10", "welfare_index", "migstock", "ols", I3, M3, "both", sample=lambda x: x.female == 0, waves_desc="all; men only"))
save(rows, OUT + '/results_r9.csv')
