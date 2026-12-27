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

# Şu an sadece bu hesaplar taranıyor (her çalıştırmada 4 hesap = 8 API isteği)
TIER1 = ["PopCrave", "PopBase", "DiscussingFilm", "FilmUpdates"]

# İleride açmak istersen: run_scraper içinde TIER1 + random.sample(TIER2, 5) yap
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
    """Hesabın son 5 tweetine bakar (tek API isteği), işlenmemiş ilkini döndürür."""
    try:
        user_id = get_user_id(username)
        if not user_id:
            return None

        tweets = client.get_users_tweets(
            id=user_id,
            max_results=5,  # X API minimum 5 istiyor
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
        print(f"  ⚠️ {username} hatası: {e}")
        return None


def run_scraper():
    accounts = TIER1

    print("\n🔍 Tarama başlıyor")
    print(f"   Hesaplar: {accounts}")

    all_tweets = []
    for username in accounts:
        print(f"  📡 @{username} taranıyor...")
        tweet = get_latest_unprocessed_tweet(username)
        if tweet:
            tweet["username"] = username
            all_tweets.append(tweet)
        time.sleep(1)

    print(f"\n✅ {len(all_tweets)} tweet çekildi, işleniyor...")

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

    print(f"\n✅ Tamamlandı — {processed} yeni reply oluşturuldu")


if __name__ == "__main__":
    run_scraper()
