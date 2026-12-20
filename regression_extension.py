"""This scipt runs the regression on the model data created in model.py"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "Data"

df = pd.read_csv(DATA_DIR / "extended_model_data.csv", parse_dates=["date"]).set_index("date").sort_index()
missing = {"metcalfe_nosupply", "metcalfe_persupply"} - set(df.columns)
assert not missing, f"Add these columns in model.py first: {missing}"
excluded_all = (df.index >= "2013-01-01") & (df.index <= "2015-03-31")

def estimate_rho(start, end, exclude, xcol):
    keep = (df.index >= start) & (df.index <= end) & ~ (excluded_all & exclude)
    sub = df.loc[keep]
    resid = sm.OLS(sub["ln_price"], sm.add_constant(sub[xcol])).fit().resid
    e = resid.reindex(df.index)
    pairs = pd.DataFrame({"e": e, "e_lag": e.shift(1)}).dropna()

    return (pairs["e"] * pairs["e_lag"]).sum() / (pairs["e_lag"] ** 2).sum()

def run(label, start, end, rho=None, exclude=True, xcol="metcalfe_log"):
    if rho is None:
        rho = estimate_rho(start, end, exclude, xcol)

    y_star = df["ln_price"] - rho * df["ln_price"].shift(1)
    x_star = df[xcol] - rho * df[xcol].shift(1)
    keep = (df.index >= start) & (df.index <= end) & ~ (excluded_all & exclude)
    fit = pd.DataFrame({"y_star": y_star, "x_star": x_star})[keep].dropna()
    m = sm.OLS(fit["y_star"], sm.add_constant(fit["x_star"])).fit()

    return {"sample": label, "regressor": xcol, "start": fit.index.min().date(), "end": fit.index.max().date(),"N": int(m.nobs),"rho": round(rho, 3), 
            "intercept": round(m.params["const"], 2),"int_SE": round(m.bse["const"], 2), "beta": round(m.params["x_star"], 2), "beta_SE": round(m.bse["x_star"], 2),
             "R2": round(m.rsquared, 2), "SE_regr": round(m.mse_resid ** 0.5, 2)}

LAST = df.index.max()
results = pd.DataFrame([run("Original (rho 0.81)", "2011-12-27", "2017-12-31", rho=0.81),
                        run("Original (rho estimated)", "2011-12-27", "2017-12-31"),
                        run("Extended (rho 0.81)", "2011-12-27", LAST, rho=0.81),
                        run("Extended (rho estimated)", "2011-12-27", LAST),
                        run("Post-2017 (rho estimated)", "2018-01-01", LAST, exclude=False),

                        #Check if Gompertz supply adjustment is what breaks after 2017
                        run("Original, no supply adjustment", "2011-12-27", "2017-12-31", xcol="metcalfe_nosupply"),
                        run("Extended, no supply adjustment", "2011-12-27", LAST, xcol="metcalfe_nosupply"),
                        run("Post-2017, no supply adjustment", "2018-01-01", LAST, exclude=False, xcol="metcalfe_nosupply"),
                        run("Original, ln(M/b)", "2011-12-27", "2017-12-31", xcol="metcalfe_persupply"),
                        run("Extended, ln(M/b)", "2011-12-27", LAST, xcol="metcalfe_persupply"),
                        run("Post-2017, ln(M/b)", "2018-01-01", LAST, exclude=False, xcol="metcalfe_persupply")])

pd.set_option("display.width", 200)
print(results.to_string(index=False))

results.to_csv(DATA_DIR / "extended_results.csv", index=False)
