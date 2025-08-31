# Sample Data Directory

This directory contains sample output files from the Twitter/X stock market scraper and analysis pipeline.

## Expected Files

### Data Files
- `tweets.csv` - Raw scraped tweets from Twitter/X
- `tweets_cleaned.parquet` - Processed and cleaned tweet data
- `twitter_cookies_v3.json` - Browser cookies for authentication (not included for privacy)

### Analysis Results
- `tfidf_top_features.png` - Visualization of top TF-IDF features
- `analysis_results.json` - Summary statistics and analysis results

## File Descriptions

### tweets.csv
Raw scraped data containing:
- username: Twitter/X username
- timestamp: Tweet timestamp
- content: Tweet text content
- replyCount, retweetCount, likeCount, quoteCount: Engagement metrics
- mentions: List of mentioned users
- hashtags: List of hashtags in the tweet

### tweets_cleaned.parquet
Processed data with:
- Deduplicated tweets
- Normalized usernames and content
- Cleaned Unicode characters
- Optimized for analysis

### tfidf_top_features.png
Visualization showing:
- Top 20 most important terms/phrases
- TF-IDF scores for each feature
- Bar chart format for easy interpretation

## Usage Notes

- These files are examples of what the pipeline produces
- Actual data will vary based on current Twitter/X content
- Parquet files can be read using pandas: `pd.read_parquet('tweets_cleaned.parquet')`
- Analysis results provide insights into stock market discussion patterns

## Privacy Notice

- Sample data has been anonymized
- No personally identifiable information is included
- Data is for demonstration purposes only
