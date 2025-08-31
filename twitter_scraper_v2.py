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
COOKIES_FILE = "twitter_cookies_v2.json"

# More realistic browser settings
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0"
]

VIEWPORT_SIZES = [
    {"width": 1920, "height": 1080},
    {"width": 1366, "height": 768},
    {"width": 1440, "height": 900}
]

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

async def extract_tweets_robust(page):
    """More robust tweet extraction with multiple selector strategies"""
    tweets_data = []
    
    # Try multiple selectors for tweets
    selectors = [
        'article[data-testid="tweet"]',
        'div[data-testid="cellInnerDiv"]',
        '[data-testid="tweetText"]',
        'article'
    ]
    
    tweets = []
    for selector in selectors:
        try:
            tweets = await page.query_selector_all(selector)
            if tweets:
                print(f"Found {len(tweets)} tweets using selector: {selector}")
                break
        except:
            continue
    
    if not tweets:
        print("No tweets found with any selector")
        return tweets_data
    
    for tweet in tweets[:50]:  # Limit to first 50 to avoid overwhelming
        try:
            # Try to get tweet text
            text_selectors = [
                '[data-testid="tweetText"]',
                'div[lang]',
                'span[dir="auto"]'
            ]
            
            content = ""
            for text_sel in text_selectors:
                try:
                    text_elem = await tweet.query_selector(text_sel)
                    if text_elem:
                        content = await text_elem.inner_text()
                        if content:
                            break
                except:
                    continue
            
            if not content:
                continue
                
            # Get username
            username = ""
            username_selectors = [
                'div[dir="ltr"] span',
                '[data-testid="User-Name"] span',
                'a[role="link"] span'
            ]
            
            for user_sel in username_selectors:
                try:
                    user_elem = await tweet.query_selector(user_sel)
                    if user_elem:
                        username = await user_elem.inner_text()
                        if username and not username.startswith('@'):
                            break
                except:
                    continue
            
            # Get timestamp
            timestamp = ""
            try:
                time_elem = await tweet.query_selector('time')
                if time_elem:
                    timestamp = await time_elem.get_attribute('datetime')
            except:
                pass
            
            # Extract mentions and hashtags
            mentions = re.findall(r'@\w+', content)
            hashtags = re.findall(r'#\w+', content)
            
            if username and content:  # Only add if we have basic info
                tweets_data.append({
                    'username': username,
                    'timestamp': timestamp,
                    'content': content,
                    'replyCount': '',
                    'retweetCount': '',
                    'likeCount': '',
                    'quoteCount': '',
                    'mentions': mentions,
                    'hashtags': hashtags
                })
                
        except Exception as e:
            continue
    
    return tweets_data

async def human_like_scroll(page):
    """More human-like scrolling behavior"""
    # Random scroll distance
    scroll_distance = random.randint(300, 800)
    await page.mouse.wheel(0, scroll_distance)
    
    # Random wait time
    wait_time = random.uniform(2.0, 5.0)
    await page.wait_for_timeout(int(wait_time * 1000))
    
    # Random mouse movement
    x = random.randint(100, 1200)
    y = random.randint(100, 600)
    await page.mouse.move(x, y, steps=random.randint(3, 10))

async def ensure_logged_in(page, context):
    print("Please log in to Twitter/X in the opened browser window.")
    print("After logging in, press ENTER here to continue scraping...")
    
    # Go to Twitter home instead of login page
    await page.goto("https://twitter.com/home")
    await page.wait_for_timeout(3000)
    
    input()
    await save_cookies(context, COOKIES_FILE)

async def main():
    async with async_playwright() as p:
        # Randomize browser settings
        user_agent = random.choice(USER_AGENTS)
        viewport = random.choice(VIEWPORT_SIZES)
        
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox'
            ]
        )
        
        context = await browser.new_context(
            user_agent=user_agent,
            viewport=viewport,
            locale="en-US",
            timezone_id="America/New_York"
        )
        
        # Add stealth scripts
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
        """)
        
        page = await context.new_page()
        
        # Load cookies if available
        cookies_loaded = await load_cookies(context, COOKIES_FILE)
        if not cookies_loaded:
            await ensure_logged_in(page, context)
        
        all_tweets = []
        seen = set()
        
        print(f"Starting to scrape tweets with hashtags: {HASHTAGS}")
        
        for hashtag in HASHTAGS:
            if len(all_tweets) >= TWEET_LIMIT:
                break
                
            print(f"\nScraping hashtag: #{hashtag}")
            
            # Use a simpler search URL
            search_url = f"https://twitter.com/search?q=%23{hashtag}&src=typed_query&f=live"
            
            try:
                await page.goto(search_url, wait_until='networkidle')
                await page.wait_for_timeout(random.uniform(3, 6) * 1000)
                
                # Check if we're blocked or redirected
                current_url = page.url
                if "login" in current_url or "something went wrong" in await page.content():
                    print(f"Detected login wall or error for #{hashtag}, skipping...")
                    continue
                
                pbar = tqdm(total=TWEET_LIMIT, desc=f"#{hashtag}", position=0, leave=True)
                
                scroll_count = 0
                max_scrolls = 20  # Limit scrolling to avoid detection
                
                while len(all_tweets) < TWEET_LIMIT and scroll_count < max_scrolls:
                    await human_like_scroll(page)
                    scroll_count += 1
                    
                    tweets = await extract_tweets_robust(page)
                    
                    new_count = 0
                    for tweet in tweets:
                        # Create unique key
                        key = (tweet['username'], tweet['content'][:100])  # Use first 100 chars of content
                        if key not in seen:
                            seen.add(key)
                            all_tweets.append(tweet)
                            new_count += 1
                            if len(all_tweets) >= TWEET_LIMIT:
                                break
                    
                    pbar.n = len(all_tweets)
                    pbar.refresh()
                    
                    if new_count == 0:
                        print(f"No new tweets found for #{hashtag}, moving to next hashtag...")
                        break
                    
                    # Random pause between scrolls
                    if random.random() < 0.3:
                        pause = random.uniform(3, 8)
                        print(f"Taking a break for {pause:.1f} seconds...")
                        await page.wait_for_timeout(int(pause * 1000))
                
                pbar.close()
                
            except Exception as e:
                print(f"Error scraping #{hashtag}: {e}")
                continue
        
        await browser.close()
        
        if all_tweets:
            df = pd.DataFrame(all_tweets)
            df.to_csv('tweets.csv', index=False)
            print(f"\nSuccessfully saved {len(df)} tweets to tweets.csv")
        else:
            print("\nNo tweets were collected. Please check your login status and try again.")

if __name__ == "__main__":
    asyncio.run(main())
