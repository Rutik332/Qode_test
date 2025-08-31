import asyncio
from playwright.async_api import async_playwright
import pandas as pd
from datetime import datetime, timedelta
import re
import json
import os
from tqdm import tqdm
import random

HASHTAGS = ["nifty50", "sensex", "intraday", "banknifty"]
TWEET_LIMIT = 2000
COOKIES_FILE = "twitter_cookies.json"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
VIEWPORT = {"width": 1280, "height": 800}

async def save_cookies(context, cookies_path):
    cookies = await context.cookies()
    with open(cookies_path, 'w', encoding='utf-8') as f:
        json.dump(cookies, f, indent=2)
    print(f"Cookies saved to {cookies_path}. You won't need to log in next time unless cookies expire.")

async def load_cookies(context, cookies_path):
    if os.path.exists(cookies_path):
        with open(cookies_path, 'r', encoding='utf-8') as f:
            cookies = json.load(f)
        await context.add_cookies(cookies)
        print(f"Loaded cookies from {cookies_path}")
        return True
    return False

async def extract_tweets(page):
    tweets_data = []
    tweet_selectors = 'article[data-testid="tweet"]'
    tweets = await page.query_selector_all(tweet_selectors)
    for tweet in tweets:
        try:
            content = await tweet.inner_text()
            username = await tweet.query_selector('div[dir="ltr"] span')
            username = await username.inner_text() if username else ''
            timestamp_elem = await tweet.query_selector('time')
            timestamp = await timestamp_elem.get_attribute('datetime') if timestamp_elem else ''
            # Engagement metrics
            metrics = await tweet.query_selector_all('div[data-testid="like"] ~ div')
            reply, retweet, like, quote = '', '', '', ''
            if len(metrics) >= 3:
                reply = await metrics[0].inner_text()
                retweet = await metrics[1].inner_text()
                like = await metrics[2].inner_text()
            # Mentions and hashtags
            mentions = re.findall(r'@\w+', content)
            hashtags = re.findall(r'#\w+', content)
            # Only add if all required fields are present
            if username and timestamp and content:
                tweets_data.append({
                    'username': username,
                    'timestamp': timestamp,
                    'content': content,
                    'replyCount': reply,
                    'retweetCount': retweet,
                    'likeCount': like,
                    'quoteCount': quote,
                    'mentions': mentions,
                    'hashtags': hashtags
                })
        except Exception as e:
            continue
    return tweets_data

async def ensure_logged_in(page, context):
    print("No cookies found. Please log in to Twitter/X in the opened browser window.")
    print("After logging in, press ENTER here to continue scraping...")
    await page.goto("https://twitter.com/login")
    input()  # Wait for user to press ENTER after login
    await save_cookies(context, COOKIES_FILE)

async def human_like_scroll(page):
    # Randomize scroll distance and sleep
    scroll_distance = random.randint(500, 2000)
    await page.mouse.wheel(0, scroll_distance)
    sleep_time = random.uniform(1.5, 4.0)
    await page.wait_for_timeout(int(sleep_time * 1000))
    # Random mouse movement
    x = random.randint(100, VIEWPORT['width'] - 100)
    y = random.randint(100, VIEWPORT['height'] - 100)
    await page.mouse.move(x, y, steps=random.randint(5, 20))

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent=USER_AGENT,
            viewport=VIEWPORT,
            locale="en-US"
        )
        page = await context.new_page()
        cookies_loaded = await load_cookies(context, COOKIES_FILE)
        if not cookies_loaded:
            await ensure_logged_in(page, context)
        all_tweets = []
        seen = set()
        since_date = (datetime.utcnow() - timedelta(days=1)).strftime('%Y-%m-%d')
        print(f"Scraping up to {TWEET_LIMIT} unique tweets from hashtags: {HASHTAGS}")
        for hashtag in HASHTAGS:
            url = f'https://twitter.com/search?q=%23{hashtag}%20since%3A{since_date}&src=typed_query&f=live'
            await page.goto(url)
            last_height = await page.evaluate('document.body.scrollHeight')
            pbar = tqdm(total=TWEET_LIMIT, desc=f"{hashtag}", position=0, leave=True)
            while len(all_tweets) < TWEET_LIMIT:
                await human_like_scroll(page)
                tweets = await extract_tweets(page)
                new_count = 0
                for t in tweets:
                    key = (t['username'], t['timestamp'], t['content'])
                    if key not in seen:
                        seen.add(key)
                        all_tweets.append(t)
                        new_count += 1
                        if len(all_tweets) >= TWEET_LIMIT:
                            break
                pbar.n = len(all_tweets)
                pbar.refresh()
                new_height = await page.evaluate('document.body.scrollHeight')
                if new_height == last_height or new_count == 0 or len(all_tweets) >= TWEET_LIMIT:
                    # Add a longer random pause to mimic human breaks
                    if random.random() < 0.3:
                        pause = random.uniform(5, 15)
                        print(f"[Human-like pause] Sleeping for {pause:.1f} seconds...")
                        await page.wait_for_timeout(int(pause * 1000))
                    break
                last_height = new_height
            pbar.close()
            if len(all_tweets) >= TWEET_LIMIT:
                break
        await browser.close()
        df = pd.DataFrame(all_tweets[:TWEET_LIMIT])
        df.to_csv('tweets.csv', index=False)
        print(f"Saved {len(df)} tweets to tweets.csv")

if __name__ == "__main__":
    asyncio.run(main())
