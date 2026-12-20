"""This file serves as my best attempt at recreating the original model in the basis paper.
For more information on equations, constants, etc: go to the readme."""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "Data"

#Declare Constants:
B = 21_000_000
A = 0.95

#----------------------------Basis Paper's Calculations----------------------------------------------------------------
df = pd.read_csv(DATA_DIR / "paper_sample.csv", parse_dates=["date"]).set_index("date")
n = df["num_wallets"]
c = df["btc_in_circulation"]

#Equations:
df["ln_price"] = np.log(df["price_usd"])
df["pairs"] = n * (n-1) / 2
df["gompertz"] = c * np.log(B / c) / 1e6
df["metcalfe_log"] = A * np.log(df["pairs"]) / df["gompertz"]

#Comparison against basis paper's data:
ex4 = pd.read_csv(DATA_DIR / "exhibit4.csv", parse_dates=["date"]).set_index("date")
cmp = df.join(ex4, how="inner")
for mine, paper in [("ln_price", "ln_price_paper"), ("num_wallets", "wallets_paper"), ("btc_in_circulation", "bitcoins_paper"),("pairs", "transaction_pairs_paper"), ("gompertz", "gompertz_paper"), ("metcalfe_log", "metcalfe_log_paper")]:
    pct = (cmp[mine] / cmp[paper] - 1) * 100
    print(f"{mine:20s} max diff {pct.abs().max():6.2f}%")

d = (cmp["ln_price"] - cmp["ln_price_paper"]).abs()
print("ln_price max abs diff", round(d.max(), 3), "on", d.idxmax().date()) # type: ignore

df.to_csv(DATA_DIR / "model_data.csv")
#----------------------------------------------------------------------------------------------------------------------

#Extended Sample Calculations:
df2 = pd.read_csv(DATA_DIR / "extended_sample.csv", parse_dates=["date"]).set_index("date")
n2 = df2["num_wallets"]
c2 = df2["btc_in_circulation"]

#Equations:
df2["ln_price"] = np.log(df2["price_usd"])
df2["pairs"] = n2 * (n2-1) / 2
df2["gompertz"] = c2 * np.log(B / c2) / 1e6
df2["metcalfe_log"] = A * np.log(df2["pairs"]) / df2["gompertz"]

#Additonal columns for alternative regressors:
df2["metcalfe_nosupply"] = A * np.log(df2["pairs"])
df2["metcalfe_persupply"] = A * (np.log(df2["pairs"]) - np.log(c2)) # type: ignore

#Comparison against basis paper's data:
ex4 = pd.read_csv(DATA_DIR / "exhibit4.csv", parse_dates=["date"]).set_index("date")
cmp = df2.join(ex4, how="inner")
for mine, paper in [("ln_price", "ln_price_paper"), ("num_wallets", "wallets_paper"), ("btc_in_circulation", "bitcoins_paper"),("pairs", "transaction_pairs_paper"), ("gompertz", "gompertz_paper"), ("metcalfe_log", "metcalfe_log_paper")]:
    pct = (cmp[mine] / cmp[paper] - 1) * 100
    print(f"{mine:20s} max diff {pct.abs().max():6.2f}%")

d2 = (cmp["ln_price"] - cmp["ln_price_paper"]).abs()
print("ln_price max abs diff", round(d2.max(), 3), "on", d2.idxmax().date()) # type: ignore

df2.to_csv(DATA_DIR / "extended_model_data.csv")

#Sanity Check:
"""print(df2[["metcalfe_nosupply", "metcalfe_persupply"]].tail())
print("Identical columns:", df2["metcalfe_nosupply"].equals(df2["metcalfe_persupply"]))"""