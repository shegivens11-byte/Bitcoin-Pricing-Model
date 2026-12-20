"""This file is the data pipeline for the price of BTC ($USD) over time.
It outputs a CSV with two columns: date, price_usd"""
import requests
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "Data"
DATA_DIR.mkdir(exist_ok=True)

#API for the price of bitcoin over time.
#Source: https://www.blockchain.com/explorer/charts/market-price
url_price = "https://api.blockchain.info/charts/market-price"
params = {"timespan": "all", "format": "json", "sampled": "false"}

#Check response:
response = requests.get(url_price, params=params, timeout=60)
print(response.status_code)
response.raise_for_status()

#Parse JSON:
values = response.json()["values"]

#Build dataframe:
price_df = pd.DataFrame(values)
price_df["date"] = pd.to_datetime(price_df["x"], unit="s").dt.normalize()
price_df = price_df.rename(columns={"y": "price_usd"})[["date", "price_usd"]]
price_df = price_df.sort_values("date").groupby("date", as_index=False).last()

#Sanity check:
print(price_df.head())
print(price_df.tail())
print(len(price_df), "rows")
print(price_df["date"].diff().dt.days.value_counts().head())

#Push to CSV:
price_df.to_csv(DATA_DIR / "price.csv", index=False)