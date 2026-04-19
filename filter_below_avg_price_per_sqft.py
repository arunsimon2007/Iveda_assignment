import pandas as pd

INPUT_FILE  = "assignment_data.csv"
OUTPUT_FILE = "below_avg_price_per_sqft.csv"

df = pd.read_csv(INPUT_FILE)

# Drop rows where sq__ft or price are zero/missing to avoid division errors
df = df[(df["sq__ft"] > 0) & (df["price"] > 0)].copy()

df["price_per_sqft"] = df["price"] / df["sq__ft"]

avg_price_per_sqft = df["price_per_sqft"].mean()
print(f"Average price/sqft : ${avg_price_per_sqft:.2f}")

below_avg = df[df["price_per_sqft"] < avg_price_per_sqft].copy()

below_avg.to_csv(OUTPUT_FILE, index=False)

print(f"Total properties    : {len(df)}")
print(f"Below average       : {len(below_avg)}")
print(f"Output written to   : {OUTPUT_FILE}")
