import os
import time
import tweepy
from dotenv import load_dotenv
from agent import process_tweet, supabase

load_dotenv()

client = tweepy.Client(
    bearer_token=os.getenv("TWITTER_BEARER_TOKEN"),
    consumer_key=os.getenv("TWITTER_CONSUMER_KEY"),
    consumer_secret=os.getenv("TWITTER_CONSUMER_SECRET"),
    access_token=os.getenv("TWITTER_ACCESS_TOKEN"),
    access_token_secret=os.getenv("TWITTER_ACCESS_TOKEN_SECRET"),
    wait_on_rate_limit=True
)

# Only these accounts are scanned for now (4 accounts = 8 API requests per run)
TIER1 = ["PopCrave", "PopBase", "DiscussingFilm", "FilmUpdates"]

# To enable these later, use TIER1 + random.sample(TIER2, 5) in run_scraper
TIER2 = [
    "billboard", "netflix", "TheAIGRID", "DEADLINE", "CinemaBlend",
    "Variety", "EW", "RottenTomatoes", "IMDb", "PrimeVideo",
    "DisneyPlus", "billieeilish", "justinbieber", "MileyCyrus",
    "katyperry", "ladygaga", "taylorswift13", "rihanna",
    "MTV", "OpenAI", "GoogleDeepMind", "AnthropicAI", "hulu"
]


def get_user_id(username: str):
    user = client.get_user(username=username)
    if user.data:
        return user.data.id
    return None


def get_latest_unprocessed_tweet(username: str):
    """Checks the account's last 5 tweets (a single API request) and returns the first unprocessed one."""
    try:
        user_id = get_user_id(username)
        if not user_id:
            return None

        tweets = client.get_users_tweets(
            id=user_id,
            max_results=5,  # the X API requires at least 5
            tweet_fields=["created_at", "text"],
            exclude=["retweets", "replies"]
        )

        if not tweets.data:
            return None

        for tweet in tweets.data:
            tweet_id = str(tweet.id)
            existing = supabase.table("generated_replies")\
                .select("id")\
                .eq("tweet_id", tweet_id)\
                .execute()

            if not existing.data:
                return {
                    "tweet_id": tweet_id,
                    "content": tweet.text,
                    "url": f"https://twitter.com/{username}/status/{tweet.id}",
                }
        return None

    except Exception as e:
        print(f"  ⚠️ Error for {username}: {e}")
        return None


def run_scraper():
    accounts = TIER1

    print("\n🔍 Starting scan")
    print(f"   Accounts: {accounts}")

    all_tweets = []
    for username in accounts:
        print(f"  📡 Scanning @{username}...")
        tweet = get_latest_unprocessed_tweet(username)
        if tweet:
            tweet["username"] = username
            all_tweets.append(tweet)
        time.sleep(1)

    print(f"\n✅ {len(all_tweets)} tweets fetched, processing...")

    processed = 0
    for tweet in all_tweets:
        result = process_tweet(
            tweet_id=tweet["tweet_id"],
            account_handle=f"@{tweet['username']}",
            content=tweet["content"],
            tweet_url=tweet["url"]
        )
        if result:
            processed += 1
        time.sleep(2)

    print(f"\n✅ Done — {processed} new replies created")


if __name__ == "__main__":
    run_scraper()
