"""This script makes the charts for: 
    (1) Number of Blockchain.info wallets over time.
    (2) Amount of Bitcoin in circulation over time.
This serves the general purpose of getting an initial look at the data. 
If any major discrepancies occured during the early process of data collection we could possibly see them in the two graphs"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent/ "Data"
FIG_DIR = Path(__file__).resolve().parent/ "Figures"
FIG_DIR.mkdir(exist_ok=True)

#We look at producing visualizations for our data:
num_df = pd.read_csv(DATA_DIR / "BTC_Data_Agg.csv", parse_dates=["date"])


#Number of Blockchain.info wallets:
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(num_df['date'], num_df['num_wallets'])

ax.set_title("Num of Blockchain.info wallets over time")
ax.set_xlabel("Date")
ax.set_ylabel("Blockchain.info wallets")
ax.grid(True, alpha=0.3)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIG_DIR / "Wallets.png", dpi=200)


#Amount of BTC in cirrculation:
fig2, ax2 = plt.subplots(figsize=(10,5))
ax2.plot(num_df["date"], num_df["btc_in_circulation"])

ax2.set_title("Amount of BTC in circulation over time")
ax2.set_xlabel("Date")
ax2.set_ylabel("Amount of BTC")
ax2.grid(True, alpha=0.3)
fig2.autofmt_xdate()
fig2.tight_layout()
fig2.savefig(FIG_DIR / "Amount_BTC.png", dpi=200)


plt.show()