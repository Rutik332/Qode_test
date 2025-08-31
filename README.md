# Twitter/X Indian Stock Market Scraper

A simple Python tool to scrape tweets about Indian stock market topics like #nifty50, #sensex, #intraday, and #banknifty.

## What it does

- Scrapes tweets from Twitter/X using browser automation
- Collects 2000+ tweets with hashtags about Indian stocks
- Cleans and processes the data
- Converts text to numbers for analysis
- Saves everything to files

## Quick Setup

1. **Install Python** (version 3.8 or higher)

2. **Install the required packages**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install browser drivers**:
   ```bash
   python -m playwright install
   ```

## How to use

### Step 1: Scrape tweets
```bash
python twitter_scraper_v3.py
```
- Opens a browser window
- You need to log in to Twitter/X manually
- Press ENTER after logging in
- It will start collecting tweets

### Step 2: Clean the data
```bash
python data_processing.py
```
- Removes duplicate tweets
- Cleans up the text
- Saves to a new file

### Step 3: Analyze the text
```bash
python text_to_signal.py
```
- Converts tweet text to numbers
- Creates a chart of important words
- Saves the results

### Step 4: View results
```bash
python view_parquet.py
```
- Shows you the collected data
- Displays statistics

## Files in this project

- `twitter_scraper_v3.py` - Main scraper (use this one)
- `data_processing.py` - Cleans the data
- `text_to_signal.py` - Analyzes the text
- `view_parquet.py` - Shows the results
- `requirements.txt` - List of needed packages

## What you get

- `tweets.csv` - Raw scraped tweets
- `tweets_cleaned.parquet` - Cleaned data
- `tfidf_top_features.png` - Chart of important words

## Notes

- This is for learning and research only
- Be respectful of Twitter/X's rules
- The scraper is slow to avoid being blocked
- You need to log in manually each time

## Troubleshooting

- If it doesn't work, try clearing cookies and logging in again
- Make sure you have a good internet connection
- If you get blocked, wait a while and try again

That's it! Simple and straightforward.
