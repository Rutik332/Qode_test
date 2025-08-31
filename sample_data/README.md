# Sample Data

This folder contains example files that the scraper creates.

## Files you'll see here:

- `tweets.csv` - The raw tweets we scraped
- `tweets_cleaned.parquet` - The cleaned up data
- `tfidf_top_features.png` - A picture showing important words

## What each file contains:

**tweets.csv** - Raw data with:
- Username of who posted
- When they posted it
- What they said
- How many likes/retweets
- Any hashtags they used

**tweets_cleaned.parquet** - Clean data with:
- No duplicate tweets
- Cleaned up text
- Ready for analysis

**tfidf_top_features.png** - A chart showing:
- The most important words people use
- How often they appear

## How to use:

- Open the CSV file in Excel or Google Sheets
- The parquet file can be opened with Python
- The PNG file is just a picture you can view

That's it!
