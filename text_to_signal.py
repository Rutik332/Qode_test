import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from joblib import Parallel, delayed
import matplotlib.pyplot as plt
import numpy as np

PARQUET_FILE = 'tweets_cleaned.parquet'
BATCH_SIZE = 10000  # For large datasets
N_JOBS = -1  # Use all available cores

# Load data in batches
def batch_generator(file, batch_size):
    for batch in pd.read_parquet(file, engine='pyarrow', columns=['content'], iterator=True, chunksize=batch_size):
        yield batch['content'].fillna('')

# Fit TF-IDF on all batches (partial fit is not supported, so we collect all text in memory-efficient way)
all_text = []
for batch in batch_generator(PARQUET_FILE, BATCH_SIZE):
    all_text.extend(batch.tolist())

vectorizer = TfidfVectorizer(max_features=1000, stop_words='english', ngram_range=(1,2))
# Parallelize the fit_transform step
X = vectorizer.fit_transform(all_text)

feature_names = vectorizer.get_feature_names_out()
mean_scores = np.asarray(X.mean(axis=0)).flatten()

top_n = 20
indices = mean_scores.argsort()[::-1][:top_n]
top_features = feature_names[indices]
top_scores = mean_scores[indices]

plt.figure(figsize=(10, 6))
plt.barh(top_features[::-1], top_scores[::-1], color='skyblue')
plt.xlabel('Mean TF-IDF Score')
plt.title('Top 20 TF-IDF Features in Tweet Content')
plt.tight_layout()
plt.savefig('tfidf_top_features.png', dpi=150)
plt.close()

print("TF-IDF vectorization complete. Top features plot saved as tfidf_top_features.png.")
