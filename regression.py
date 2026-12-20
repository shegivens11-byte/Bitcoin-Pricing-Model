"""This script runs the regression for the basis paper's sample (2011-12-27 to 2017-12-31)."""
import pandas as pd
import statsmodels.api as sm
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "Data"

#Declare constant:
RHO = 0.81

#Read from csv:
df = pd.read_csv(DATA_DIR / "model_data.csv", parse_dates=["date"]).set_index("date").sort_index()

#Create second price column:
ex4 = pd.read_csv(DATA_DIR / "exhibit4.csv", parse_dates=["date"]).set_index("date")
df["ln_price_paperpx"] = ex4["ln_price_paper"].reindex(df.index).fillna(df["ln_price"])

#Excluded dates (reference readme):
excluded = (df.index >= "2013-01-01") & (df.index <= "2015-03-31")

def run(price_col, model_type):
    y_star = df[price_col] - RHO * df[price_col].shift(1)
    x_star = df["metcalfe_log"] - RHO * df["metcalfe_log"].shift(1)

    fit = pd.DataFrame({"y_star": y_star, "x_star": x_star})[~excluded].dropna()
    model = sm.OLS(fit["y_star"], sm.add_constant(fit["x_star"])).fit()

    print(f"{model_type}:")
    print(f"Observations:   {int(model.nobs)}")
    print(f"Intercept:      {model.params['const']:.2f} (SE {model.bse['const']:.2f})")
    print(f"Metcalfe Coefficient:       {model.params['x_star']:.2f} (SE {model.bse['x_star']:.2f})")
    print(f"R squared:      {model.rsquared:.2f}")
    print(f"Std error of regression:         {model.mse_resid ** 0.5:.2f}")
    return model, fit

model_recreated, fit_own = run("ln_price", "Scraped prices")
model_originial, fit_pap = run("ln_price_paperpx", "Basis paper's prices")

fit_own.to_csv(DATA_DIR / "regression_data.csv")
model_recreated.params.to_csv(DATA_DIR / "regression_params.csv")

