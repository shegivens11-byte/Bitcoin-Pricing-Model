"""This script creates exhibit 5 (Results of Model Calculation Plot) for the extended model."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

#Path directories:
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "Data"
FIG_DIR = ROOT / "Figures"
FIG_DIR.mkdir(exist_ok=True)

#Declare constants:
B = 21_000_000
A = 0.95
START = "2011-12-27"
PAPER_END = "2017-12-31"
BLUE = "#257de0"
ORANGE = "#f47230"
GRAY = "#666666"

#Daily metcalfe value formulas:
daily = pd.read_csv(DATA_DIR / "BTC_Data_Agg.csv", parse_dates=["date"]).set_index("date").sort_index()
daily = daily.loc[START:].copy()
n, c = daily["num_wallets"], daily["btc_in_circulation"]
daily["metcalfe_log"] = A * np.log(n * (n-1) / 2) / (c * np.log(B/c) / 1e6)
daily["metcalfe_usd"] = np.exp(daily["metcalfe_log"])
daily.to_csv(DATA_DIR / "daily_metcalfe_extended.csv")

print(f"Data runs {daily.index.min().date()} to {daily.index.max().date()}")
for d in [PAPER_END, daily.index.max()]:
    row = daily.loc[:d].iloc[-1]
    print(f"{row.name.date()}: price ${row['price_usd']:,.0f}, Metcalfe value ${row['metcalfe_usd']:,.0f}") # type: ignore

#Create exhibit 5 plot:
fig, ax = plt.subplots(figsize=(11, 5.5))
ax.plot(daily.index, daily["price_usd"], color=BLUE, linewidth=1.5, label="Bitcoin price")
ax.plot(daily.index, daily["metcalfe_usd"], color=ORANGE, linewidth=2, label="Metcalfe value (paper's model)")
ax.axvline(pd.Timestamp(PAPER_END), color=GRAY, linestyle="--", linewidth=1) # type: ignore
ax.text(pd.Timestamp(PAPER_END), 0.97, "End of paper's sample", transform=ax.get_xaxis_transform(), color=GRAY, va="top", fontsize=9) # type: ignore
ax.set_yscale("log")
ax.set_title("Metcalfe value vs, Bitcoin Price (usd), extended to the present")
ax.set_ylabel("USD (log scale)")
ax.grid(True, alpha=0.3)
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 0.92))
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIG_DIR / "Exhibit5_extended.png", dpi=200)
plt.show()