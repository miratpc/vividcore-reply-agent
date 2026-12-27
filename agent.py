import os
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI
import anthropic

load_dotenv()

BRAND_HANDLE = os.getenv("BRAND_HANDLE")
if not BRAND_HANDLE:
    raise RuntimeError("BRAND_HANDLE is not set in .env (e.g. @your_handle)")

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
anthropic_client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def get_embedding(text: str) -> list:
    response = openai_client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding


def find_similar_replies(tweet_content: str, limit: int = 5) -> list:
    embedding = get_embedding(tweet_content)
    result = supabase.rpc("match_reply_examples", {
        "query_embedding": embedding,
        "match_threshold": 0.3,
        "match_count": limit
    }).execute()
    print(f"  🔍 Vector search: {len(result.data)} similar examples found")
    return result.data


def generate_replies(tweet_content: str, account_handle: str) -> list:
    similar_replies = find_similar_replies(tweet_content)

    examples_text = ""
    if similar_replies:
        examples_text = "\n\nSimilar comments that did well in the past (TONE/STYLE reference only, do not copy them word for word):\n"
        for r in similar_replies:
            examples_text += f"- {r['content']}\n"

    prompt = f"""You are the Twitter account {BRAND_HANDLE}. You create content about AI, cinema, TV series and pop culture.

Write 1 reply to the tweet below.

RULES:
- Be short and punchy (max 2 sentences, it can run slightly longer if needed)
- Write like a human, not like a bot
- Be witty or thought-provoking
- You can use emoji, but don't overdo it
- Write in English (the target audience is global)

RESEARCH INSTRUCTIONS:
- If the tweet requires specific information about a person, event, or series/film (a death, finale, award, career detail, etc.), use web_search to research current and accurate information
- Don't settle for only the information in the tweet text without researching; add real context
- For simple/general tweets (a birthday, a photo, etc.) you don't need to do research

SAFETY RULES (very important):
- Comment ONLY with verified information; don't add anything about a person that you don't know or that is doubtful
- Don't speculate, and don't make unverified claims
- On sensitive topics such as death, illness, scandal or a breakup, use a respectful and neutral tone; never be mocking
- Don't use language that demeans, belittles or insults anyone
- If there is uncertainty, write a general and safe comment

OUTPUT FORMAT (very important):
- Write ONLY the reply text. Do NOT write explanations, your thought process, or notes such as "insufficient context".
- Even if there isn't enough context, write only the reply text.

TWEET: {tweet_content}
SOURCE: {account_handle}
{examples_text}"""

    message = anthropic_client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        tools=[{
            "type": "web_search_20250305",
            "name": "web_search",
            "max_uses": 2
        }],
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = ""
    for block in message.content:
        if block.type == "text":
            response_text += block.text

    response_text = response_text.strip()

    # If Claude writes an explanation plus the reply, take the last line (the actual reply)
    if len(response_text) > 280 or "\n" in response_text:
        lines = [l.strip() for l in response_text.split("\n") if l.strip()]
        response_text = lines[-1] if lines else response_text

    return [response_text]


def process_tweet(tweet_id: str, account_handle: str, content: str, tweet_url: str):
    print(f"\n📌 New tweet: {account_handle}")
    print(f"Content: {content[:100]}...")

    existing = supabase.table("generated_replies")\
        .select("id")\
        .eq("tweet_id", tweet_id)\
        .execute()

    if existing.data:
        print("  ⏭️ Already processed, skipping")
        return []

    supabase.table("monitored_tweets").upsert({
        "tweet_id": tweet_id,
        "account_handle": account_handle,
        "content": content,
        "tweet_url": tweet_url
    }, on_conflict="tweet_id").execute()

    replies = generate_replies(content, account_handle)

    print("\n💬 Suggested reply:")
    for i, reply in enumerate(replies, 1):
        print(f"{i}. {reply}")
        supabase.table("generated_replies").insert({
            "tweet_id": tweet_id,
            "reply_text": reply,
            "status": "pending"
        }).execute()

    return replies


if __name__ == "__main__":
    print("✅ Testing connections...")
    accounts = supabase.table("target_accounts").select("*").execute()
    print(f"✅ Supabase connection OK — {len(accounts.data)} target accounts")

    test_replies = generate_replies(
        "Billie Eilish just announced her new album dropping next month!",
        "@PopCrave"
    )
    print(f"\n✅ Claude connection OK — {test_replies[0]}")
