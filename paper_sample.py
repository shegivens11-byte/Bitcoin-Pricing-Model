"""This file pulls the orginal sample used in the basis paper. 
This sample is used to cross check between the data we got and the original paper"""
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "Data"

#Read from BTC_Data_Agg.csv:
df = pd.read_csv(DATA_DIR / "BTC_Data_Agg.csv", parse_dates=["date"]).set_index("date").sort_index()

#Define the start and end dates of the sample used in the original paper:
PAPER_START = "2011-12-27"
PAPER_END = "2017-12-31"

#Sample creation:
dates = pd.date_range(PAPER_START, PAPER_END, freq="61D")
assert len(dates) == 37 and dates[-1] == pd.Timestamp(PAPER_END)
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
paper.to_csv(DATA_DIR/ "paper_sample.csv")