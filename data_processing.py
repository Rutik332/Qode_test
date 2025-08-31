import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import re
from concurrent.futures import ThreadPoolExecutor

INPUT_CSV = 'tweets.csv'
OUTPUT_PARQUET = 'tweets_cleaned.parquet'
CHUNK_SIZE = 10000  # Adjust based on memory

# Helper functions
def normalize_list_column(col):
    return [i.lower().strip() for i in eval(col)] if pd.notnull(col) and col.startswith('[') else []

def clean_content(text):
    if pd.isnull(text):
        return ''
    text = re.sub(r'[\x00-\x1F\x7F]', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def process_chunk(chunk):
    chunk = chunk.drop_duplicates(subset=['content', 'timestamp'])
    chunk['username'] = chunk['username'].str.lower().str.strip()
    chunk['hashtags'] = chunk['hashtags'].apply(normalize_list_column)
    chunk['mentions'] = chunk['mentions'].apply(normalize_list_column)
    chunk['content'] = chunk['content'].apply(clean_content)
    return chunk

# Process in chunks and concatenate
chunks = []
with ThreadPoolExecutor() as executor:
    futures = []
    for chunk in pd.read_csv(INPUT_CSV, dtype=str, encoding='utf-8', chunksize=CHUNK_SIZE):
        futures.append(executor.submit(process_chunk, chunk))
    for future in futures:
        chunks.append(future.result())

# Concatenate all processed chunks and deduplicate again
df = pd.concat(chunks, ignore_index=True)
df = df.drop_duplicates(subset=['content', 'timestamp'])

table = pa.Table.from_pandas(df)
pq.write_table(table, OUTPUT_PARQUET)

print(f"Cleaned and saved {len(df)} unique tweets to {OUTPUT_PARQUET}")
