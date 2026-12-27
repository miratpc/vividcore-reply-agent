import os
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI
import anthropic

load_dotenv()

BRAND_HANDLE = os.getenv("BRAND_HANDLE")
if not BRAND_HANDLE:
    raise RuntimeError("BRAND_HANDLE .env içinde tanımlı değil (örn. @your_handle)")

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
    print(f"  🔍 Vector search: {len(result.data)} benzer örnek bulundu")
    return result.data


def generate_replies(tweet_content: str, account_handle: str) -> list:
    similar_replies = find_similar_replies(tweet_content)

    examples_text = ""
    if similar_replies:
        examples_text = "\n\nGeçmişte tutan benzer yorumlar (sadece TON/STİL referansı, birebir kopyalama):\n"
        for r in similar_replies:
            examples_text += f"- {r['content']}\n"

    prompt = f"""Sen {BRAND_HANDLE} Twitter hesabısın. AI, sinema, dizi ve pop kültür alanında içerik üretiyorsun.

Aşağıdaki tweete 1 reply yaz.

KURALLAR:
- Kısa ve etkili ol (max 2 cümle, gerekirse biraz uzayabilir)
- İnsan gibi yaz, bot gibi değil
- Esprili veya düşündürücü ol
- Emoji kullanabilirsin ama abartma
- İngilizce yaz (hedef kitle global)

ARAŞTIRMA TALİMATI:
- Eğer tweet bir kişi, olay, dizi/film hakkında spesifik bilgi gerektiriyorsa (ölüm, final, ödül, kariyer detayı vb.), web_search kullanarak güncel ve doğru bilgi araştır
- Araştırmadan sadece tweet metnindeki bilgiyle yetinme, gerçek bağlam ekle
- Basit/genel tweetlerde (doğum günü, fotoğraf vb.) araştırma yapmana gerek yok

GÜVENLİK KURALLARI (çok önemli):
- SADECE doğrulanmış bilgiyle yorum yap, kişi hakkında bilmediğin/şüpheli bilgi ekleme
- Spekülasyon yapma, doğrulanmamış iddialarda bulunma
- Ölüm, hastalık, skandal, ayrılık gibi hassas konularda saygılı ve nötr bir ton kullan, asla alaycı olma
- Kimseyi aşağılayan, küçümseyen veya hakaret içeren bir dil kullanma
- Belirsizlik varsa genel ve güvenli bir yorum yap

ÇIKTI FORMATI (çok önemli):
- SADECE reply metnini yaz. Açıklama, düşünce süreci, "bağlam yetersiz" gibi notlar YAZMA.
- Yeterli bağlam olmasa bile sadece reply metnini yaz.

TWEET: {tweet_content}
KAYNAK: {account_handle}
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

    # Claude açıklama + reply yazarsa son satırı (gerçek reply) al
    if len(response_text) > 280 or "\n" in response_text:
        lines = [l.strip() for l in response_text.split("\n") if l.strip()]
        response_text = lines[-1] if lines else response_text

    return [response_text]


def process_tweet(tweet_id: str, account_handle: str, content: str, tweet_url: str):
    print(f"\n📌 Yeni tweet: {account_handle}")
    print(f"İçerik: {content[:100]}...")

    existing = supabase.table("generated_replies")\
        .select("id")\
        .eq("tweet_id", tweet_id)\
        .execute()

    if existing.data:
        print("  ⏭️ Zaten işlenmiş, atlanıyor")
        return []

    supabase.table("monitored_tweets").upsert({
        "tweet_id": tweet_id,
        "account_handle": account_handle,
        "content": content,
        "tweet_url": tweet_url
    }, on_conflict="tweet_id").execute()

    replies = generate_replies(content, account_handle)

    print("\n💬 Reply önerisi:")
    for i, reply in enumerate(replies, 1):
        print(f"{i}. {reply}")
        supabase.table("generated_replies").insert({
            "tweet_id": tweet_id,
            "reply_text": reply,
            "status": "pending"
        }).execute()

    return replies


if __name__ == "__main__":
    print("✅ Bağlantılar test ediliyor...")
    accounts = supabase.table("target_accounts").select("*").execute()
    print(f"✅ Supabase bağlantısı OK — {len(accounts.data)} hedef hesap")

    test_replies = generate_replies(
        "Billie Eilish just announced her new album dropping next month!",
        "@PopCrave"
    )
    print(f"\n✅ Claude bağlantısı OK — {test_replies[0]}")
