import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm

warnings.filterwarnings("ignore")

path = "../../data/data_clean.csv"
d = pd.read_csv(path, low_memory=False)
items = ["jobs", "healthcare", "old_age", "unemployed", "income_diff", "housing"]
d["country"] = d["iso_country"].astype(int)
d["welfare_index"] = d[items].mean(axis=1, skipna=False)

cols = ["welfare_index", "migstock", "country", "wave", "age", "educ", "female", "employed", "log_gdp", "wdi_unempilo"]
s = d[cols].dropna().copy()

X = s[["migstock", "age", "educ", "female", "employed", "log_gdp", "wdi_unempilo"]].copy()
X = X.join(pd.get_dummies(s["wave"], prefix="w", drop_first=True).astype(float))
X = X.join(pd.get_dummies(s["country"], prefix="c", drop_first=True).astype(float))
X = sm.add_constant(X.astype(float))

res = sm.OLS(s["welfare_index"], X).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(s["country"])[0]})
ame = res.params["migstock"]
se = res.bse["migstock"]
p = res.pvalues["migstock"]
lo, hi = res.conf_int().loc["migstock"]
print(f"AME per 1pp immigrant share: {ame:.5f}")
print(f"SE: {se:.5f}  p-value: {p:.4f}  95% CI: [{lo:.5f}, {hi:.5f}]  N: {int(res.nobs)}")
