import asyncio
from playwright.async_api import async_playwright
import pandas as pd
from datetime import datetime, timedelta
import re
import json
import os
from tqdm import tqdm
import random
import time

HASHTAGS = ["nifty50", "sensex", "intraday", "banknifty"]
TWEET_LIMIT = 2000
COOKIES_FILE = "twitter_cookies_v3.json"
BATCH_SIZE = 100  # Process in smaller batches

async def save_cookies(context, cookies_path):
    cookies = await context.cookies()
    with open(cookies_path, 'w', encoding='utf-8') as f:
        json.dump(cookies, f, indent=2)
    print(f"Cookies saved to {cookies_path}")

async def load_cookies(context, cookies_path):
    if os.path.exists(cookies_path):
        try:
            with open(cookies_path, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            await context.add_cookies(cookies)
            print(f"Loaded cookies from {cookies_path}")
            return True
        except Exception as e:
            print(f"Error loading cookies: {e}")
    return False

async def extract_tweets_conservative(page):
    """Conservative tweet extraction with better error handling"""
    tweets_data = []
    
    try:
        # Wait for tweets to load
        await page.wait_for_selector('article[data-testid="tweet"]', timeout=10000)
        
        # Get visible tweets only
        tweets = await page.query_selector_all('article[data-testid="tweet"]')
        
        if not tweets:
            print("No tweets found on page")
            return tweets_data
        
        print(f"Found {len(tweets)} tweets, processing first 20...")
        
        # Process only first 20 tweets to avoid overwhelming
        for tweet in tweets[:20]:
            try:
                # Get tweet text
                text_elem = await tweet.query_selector('[data-testid="tweetText"]')
                if not text_elem:
                    continue
                    
                content = await text_elem.inner_text()
                if not content or len(content) < 10:
                    continue
                
                # Get username - try multiple approaches
                username = ""
                username_elem = await tweet.query_selector('div[dir="ltr"] span')
                if username_elem:
                    username = await username_elem.inner_text()
                
                if not username:
                    # Try alternative selector
                    username_elem = await tweet.query_selector('[data-testid="User-Name"] span')
                    if username_elem:
                        username = await username_elem.inner_text()
                
                # Get timestamp
                timestamp = ""
                time_elem = await tweet.query_selector('time')
                if time_elem:
                    timestamp = await time_elem.get_attribute('datetime')
                
                # Extract mentions and hashtags
                mentions = re.findall(r'@\w+', content)
                hashtags = re.findall(r'#\w+', content)
                
                if username and content:
                    tweets_data.append({
                        'username': username.strip(),
                        'timestamp': timestamp,
                        'content': content.strip(),
                        'replyCount': '',
                        'retweetCount': '',
                        'likeCount': '',
                        'quoteCount': '',
                        'mentions': mentions,
                        'hashtags': hashtags
                    })
                    
            except Exception as e:
                continue
                
    except Exception as e:
        print(f"Error extracting tweets: {e}")
    
    return tweets_data

async def conservative_scroll(page):
    """Very conservative scrolling with long delays"""
    # Small scroll distance
    scroll_distance = random.randint(200, 400)
    await page.mouse.wheel(0, scroll_distance)
    
    # Long wait time
    wait_time = random.uniform(4.0, 8.0)
    await page.wait_for_timeout(int(wait_time * 1000))
    
    # Random mouse movement
    x = random.randint(200, 1000)
    y = random.randint(200, 500)
    await page.mouse.move(x, y, steps=random.randint(5, 15))

async def ensure_logged_in(page, context):
    print("Please log in to Twitter/X in the opened browser window.")
    print("After logging in, press ENTER here to continue scraping...")
    
    await page.goto("https://twitter.com/home")
    await page.wait_for_timeout(5000)
    
    input()
    await save_cookies(context, COOKIES_FILE)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor'
            ]
        )
        
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1366, "height": 768},
            locale="en-US",
            timezone_id="America/New_York"
        )
        
        # Add stealth scripts
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
        """)
        
        page = await context.new_page()
        
        # Load cookies if available
        cookies_loaded = await load_cookies(context, COOKIES_FILE)
        if not cookies_loaded:
            await ensure_logged_in(page, context)
        
        all_tweets = []
        seen = set()
        
        print(f"Starting conservative scraping for hashtags: {HASHTAGS}")
        print("This will be slower but more reliable...")
        
        for hashtag in HASHTAGS:
            if len(all_tweets) >= TWEET_LIMIT:
                break
                
            print(f"\nScraping hashtag: #{hashtag}")
            
            # Use simple search URL
            search_url = f"https://twitter.com/search?q=%23{hashtag}&src=typed_query"
            
            try:
                await page.goto(search_url)
                await page.wait_for_timeout(random.uniform(5, 10) * 1000)
                
                # Check for errors
                page_content = await page.content()
                if "something went wrong" in page_content.lower() or "rate limit" in page_content.lower():
                    print(f"Detected error page for #{hashtag}, waiting 30 seconds...")
                    await page.wait_for_timeout(30000)
                    continue
                
                pbar = tqdm(total=TWEET_LIMIT, desc=f"#{hashtag}", position=0, leave=True)
                
                scroll_count = 0
                max_scrolls = 15  # Conservative limit
                consecutive_empty = 0
                
                while len(all_tweets) < TWEET_LIMIT and scroll_count < max_scrolls:
                    await conservative_scroll(page)
                    scroll_count += 1
                    
                    tweets = await extract_tweets_conservative(page)
                    
                    new_count = 0
                    for tweet in tweets:
                        # Create unique key
                        key = (tweet['username'], tweet['content'][:50])
                        if key not in seen:
                            seen.add(key)
                            all_tweets.append(tweet)
                            new_count += 1
                            if len(all_tweets) >= TWEET_LIMIT:
                                break
                    
                    pbar.n = len(all_tweets)
                    pbar.refresh()
                    
                    if new_count == 0:
                        consecutive_empty += 1
                        if consecutive_empty >= 3:
                            print(f"No new tweets for 3 consecutive scrolls, moving to next hashtag...")
                            break
                    else:
                        consecutive_empty = 0
                    
                    # Take breaks between batches
                    if len(all_tweets) % BATCH_SIZE == 0 and len(all_tweets) > 0:
                        pause = random.uniform(10, 20)
                        print(f"Collected {len(all_tweets)} tweets, taking a {pause:.1f} second break...")
                        await page.wait_for_timeout(int(pause * 1000))
                
                pbar.close()
                
                # Long pause between hashtags
                if len(all_tweets) < TWEET_LIMIT:
                    pause = random.uniform(15, 30)
                    print(f"Pausing {pause:.1f} seconds before next hashtag...")
                    await page.wait_for_timeout(int(pause * 1000))
                
            except Exception as e:
                print(f"Error scraping #{hashtag}: {e}")
                await page.wait_for_timeout(30000)  # Wait 30 seconds on error
                continue
        
        await browser.close()
        
        if all_tweets:
            df = pd.DataFrame(all_tweets)
            df.to_csv('tweets.csv', index=False)
            print(f"\nSuccessfully saved {len(df)} tweets to tweets.csv")
            
            # Show some statistics
            print(f"\nStatistics:")
            print(f"- Total tweets collected: {len(df)}")
            print(f"- Unique usernames: {df['username'].nunique()}")
            print(f"- Hashtags found: {sum(len(h) for h in df['hashtags'])}")
        else:
            print("\nNo tweets were collected. The scraper may have been blocked.")

if __name__ == "__main__":
    asyncio.run(main())
