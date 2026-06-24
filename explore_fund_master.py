import pandas as pd

df = pd.read_csv("data/raw/01_fund_master.csv")

print("Fund Houses")
print(df["fund_house"].unique())

print("Categories")
print(df["category"].unique())

print("Sub Categories")
print(df["sub_category"].unique())

print("Risk category")
print(df["risk_category"].unique())