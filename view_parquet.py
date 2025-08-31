import pandas as pd

PARQUET_FILE = 'tweets_cleaned.parquet'

# Load the Parquet file
df = pd.read_parquet(PARQUET_FILE)

# Display the first 10 rows
print(df.head(10))

# Optionally, print the columns and shape
print(f"\nColumns: {list(df.columns)}")
print(f"Total rows: {len(df)}")
