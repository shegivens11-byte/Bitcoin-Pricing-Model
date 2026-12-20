"""This script serves the purpose of recreating the original exhibits:
    (5) Results of Model Calculations Plot.
    (7) Change in Bitcoin Price vs. Change in Metcalfe Value.
    (8) Price Deviation from Metcalfe Value.
Additionally, this script computes the Wilcoxon Signed-Rank test used in the original paper.
We run 3 seperate Wilcoxon Signed-Rank tests to determine which of 3 defined data sets were used by the basis paper.
For clarification about this reference the readme.md"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from pathlib import Path

#Define Directory for data and create figures folder for output.
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "Data"
FIG_DIR = ROOT / "Figures"
FIG_DIR.mkdir(exist_ok=True)

#Define constant values:
B = 21_000_000
A = 0.95
START = "2011-12-27"
END = "2017-12-31"
BLUE = "#257de0"
ORANGE = "#f47230"
GRAY = "#666666"

#Read in regression results:
params = pd.read_csv(DATA_DIR / "regression_params.csv", index_col=0).iloc[:,0]
beta = params["x_star"]

#Calculate Daily Metcalfe value in dollars:
daily = pd.read_csv(DATA_DIR / "BTC_Data_Agg.csv", parse_dates=["date"]).set_index("date").sort_index()
daily = daily.loc[START:END].copy()
n = daily["num_wallets"]
c = daily["btc_in_circulation"]
daily["metcalfe_log"] = A * np.log(n * (n-1) / 2) / (c * np.log(B / c) / 1e6)

daily["metcalfe_usd"] = np.exp(daily["metcalfe_log"])
daily["deviation"] = daily["price_usd"] / daily["metcalfe_usd"] - 1
daily.to_csv(DATA_DIR / "daily_metcalfe.csv")
peak = daily["deviation"].idxmax()
print(f"Peak deviation {daily['deviation'].max():.0%} on {peak.date()}") # type: ignore

#Exhibit 5:
fig, ax = plt.subplots(figsize=(10,5))
ax.plot(daily.index, daily["price_usd"], color=BLUE, linewidth=1.5, label="Bitcoin price")
ax.plot(daily.index, daily["metcalfe_usd"], color=ORANGE, linewidth=2, label="Metcalfe value")
ax.set_yscale("log")
ax.set_title("Metcalfe value vs. Bitcoin price (USD)")
ax.set_ylabel("USD (log scale)")
ax.grid(True, alpha=0.3)
ax.legend(frameon = False)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIG_DIR / "Exhibit5.png", dpi=200)

#Exhibit 7:
fit = pd.read_csv(DATA_DIR / "regression_data.csv", index_col=0)
xs = np.linspace(fit["x_star"].min(), fit["x_star"].max(), 50)
fig, ax = plt.subplots(figsize=(7,5))
ax.scatter(fit["x_star"], fit["y_star"], s=40, color=BLUE, edgecolor="white", linewidth=1)
ax.plot(xs, params["const"] + beta * xs, color=GRAY, linestyle=":", linewidth=2)
ax.set_title("Change in Bitcoin price vs. change in Metcalfe value")
ax.set_xlabel("Change in Metcalfe value")
ax.set_ylabel("Change in Bitcoin price")
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(FIG_DIR / "Exhibit7.png", dpi = 200)

#Exhibit 8:
fig, ax = plt.subplots(figsize=(10,5))
ax.plot(daily.index, daily["deviation"] * 100, color=BLUE, linewidth=1.5)
ax.axhline(0, color=GRAY, linewidth=1)
ax.set_title("Price deviation from Metcalfe value")
ax.set_ylabel("percent above / below Metcalfe value")
ax.grid(True, alpha=0.3)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIG_DIR / "Exhibit8.png", dpi=200)

#Wilcoxon Signed-Rank Test:
def wilcoxin_z(x, label):
    x= x.dropna()
    res = stats.wilcoxon(x, method="approx")
    z = res.zstatistic # type: ignore
    print(f"{label:28s} n={len(x):5d} median = {np.median(x):+.3f} z={z:+.2f} p={res.pvalue:.2e}") # type: ignore

log_dev = np.log(daily["price_usd"]) - np.log(daily["metcalfe_usd"])
wilcoxin_z(log_dev, "Daily, full period")
excluded = (log_dev.index >= "2013-01-01") & (log_dev.index <= "2015-03-31") # type: ignore
wilcoxin_z(log_dev[~excluded], "Daily, excluding 2013-2015 Q1")
wilcoxin_z(np.log(daily["price_usd"].reindex(fit.index.map(pd.Timestamp))) - np.log(daily["metcalfe_usd"].reindex(fit.index.map(pd.Timestamp))), "Regression sample (23)")

#This was the original papers z-score:
print("Paper: z = -3.34")

plt.show()