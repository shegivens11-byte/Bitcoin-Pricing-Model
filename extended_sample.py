"""This file creates the sample extended to the modern day."""
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "Data"

#Read from BTC_Data_Agg.csv:
df = pd.read_csv(DATA_DIR / "BTC_Data_Agg.csv", parse_dates=["date"]).set_index("date").sort_index()


#Sample creation:
dates = pd.date_range("2011-12-27", df.index.max(), freq="61D")
assert list(dates[:37]) == list(pd.date_range("2011-12-27", "2017-12-31", freq="61D"))
assert df.index.min() <= dates[0] and df.index.max() >= dates[-1]

paper = df.reindex(dates, method="ffill")
paper.index.name = "date"

#Which sample dates had no row of their own: 
filled = [d.date() for d in dates if d not in df.index]
print("Forward-filled sample dates:", filled)

#Sanity Checks:
print(len(paper), "observations")
print(paper.head(3))
print(paper.tail(3))
print(paper.isna().sum())

#Push to csv:
paper.to_csv(DATA_DIR/ "extended_sample.csv")