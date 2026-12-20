"""This file is the data pipeline for the number of wallets created on Blockchain.com over time.
It ouputs a CSV with two columns: date, num_wallets."""
import requests
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "Data"
DATA_DIR.mkdir(exist_ok=True)

#API for Blockchain.com wallet users.
#URL link: https://www.blockchain.com/explorer/charts/my-wallet-n-users

url_nwallets = "https://api.blockchain.info/charts/my-wallet-n-users"
params = {"timespan": "all", "format": "json", "sampled": "false"}

#Check response
response = requests.get(url_nwallets, params=params, timeout=60)
print(response.status_code)
response.raise_for_status()

#The following gives output if csv does not complie.
#Uncomment and run if problems occur.
"""print(response.headers.get("content-type"))
print(response.url)
print(repr(response.text[:500]))"""

#Parse JSON
nwallets_data = response.json()
values = nwallets_data["values"]


#Build dataframe
nwallets_df = pd.DataFrame(values)
nwallets_df["date"] = pd.to_datetime(nwallets_df["x"], unit="s").dt.normalize()
nwallets_df = nwallets_df.rename(columns={"y": "num_wallets"})
nwallets_df = nwallets_df[["date", "num_wallets"]]
nwallets_df = nwallets_df.sort_values("date").groupby("date", as_index=False).last()

#Sanity Check
print(nwallets_df.head())
print(nwallets_df.tail())
print(len(nwallets_df), "rows")
print(nwallets_df.max())
print(nwallets_df["date"].diff().dt.days.value_counts().head())


#Push to CSV
nwallets_df.to_csv(DATA_DIR / "num_wallets.csv", index=False)
