import os
import time
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI

load_dotenv()

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

EXAMPLES = [
    # 1. Doğum günü
    {"content": "Turning 30 and somehow still has that same energy from a decade ago. Time really isn't real.", "category": "birthday"},
    {"content": "Happy birthday to the icon, still undefeated after all these years.", "category": "birthday"},
    {"content": "30 looks good on her. Genuinely unfair how well she's aging.", "category": "birthday"},

    # 2. İki aktör birlikte fotoğraf
    {"content": "The chemistry in this photo alone could carry a whole movie.", "category": "celebrity_photo"},
    {"content": "Casting director, take notes. This needs to be a project immediately.", "category": "celebrity_photo"},
    {"content": "This duo together for five seconds and the internet is already manifesting a movie.", "category": "celebrity_photo"},

    # 3. Yeni fragman
    {"content": "That one shot in the trailer just sold the entire movie for me.", "category": "trailer"},
    {"content": "The score in this trailer is doing a lot of heavy lifting and I'm here for it.", "category": "trailer"},
    {"content": "Two minutes and they already gave away the best line. Bold strategy.", "category": "trailer"},

    # 4. Ölüm haberi
    {"content": "Rest in peace. That role will always be one of the great performances.", "category": "death"},
    {"content": "Gave us decades of work that shaped how we watch film. Gone too soon.", "category": "death"},
    {"content": "Hard to put into words what this person meant to the industry. Rest easy.", "category": "death"},

    # 5. Yeni çift haberi
    {"content": "Nobody saw this coming and yet here we are, completely invested.", "category": "new_couple"},
    {"content": "The way fans are already writing the fanfic in real time.", "category": "new_couple"},
    {"content": "This is either the start of something great or the next big breakup headline.", "category": "new_couple"},

    # 6. Albüm başarısı
    {"content": "Million streams in a week and the album's only been out a week. She's not playing fair.", "category": "album_success"},
    {"content": "This is what happens when you make an album instead of a playlist filler.", "category": "album_success"},
    {"content": "Every track a single. That's how you know the album was actually finished before release.", "category": "album_success"},

    # 7. Dizi sezonu final
    {"content": "That ending was either genius or a war crime, no in between.", "category": "season_finale"},
    {"content": "Just unraveled three seasons of theories in ten minutes.", "category": "season_finale"},
    {"content": "Whoever wrote that finale deserves a raise and a long vacation.", "category": "season_finale"},

    # 8. Ödül kazanma
    {"content": "Finally. They got one right this time.", "category": "award_win"},
    {"content": "Years of being slept on and now the trophy case agrees with us.", "category": "award_win"},
    {"content": "The speech alone deserved a separate award.", "category": "award_win"},

    # 9. Dizi final yapıyor (show ending)
    {"content": "We watched these characters grow up with us. This one's going to hurt.", "category": "show_ending"},
    {"content": "No show has earned its ending more than this one has.", "category": "show_ending"},
    {"content": "Ending on their own terms instead of getting cancelled is rare. Respect.", "category": "show_ending"},

    # 10. Yeniden buluşma (reunion)
    {"content": "The cast looking exactly the same while we've aged a decade is deeply unfair.", "category": "reunion"},
    {"content": "This photo just unlocked a core memory I didn't know I had.", "category": "reunion"},
    {"content": "Reunion energy hitting different when the chemistry never actually left.", "category": "reunion"},

    # 11. Skandal/tartışma
    {"content": "The way this timeline is choosing chaos today.", "category": "drama"},
    {"content": "Everyone's already picked a side and the facts haven't even loaded yet.", "category": "drama"},
    {"content": "This is going to be a multi day saga and everyone knows it.", "category": "drama"},

    # 12. Yeni single çıkışı
    {"content": "First listen and this is already on loop. No skips.", "category": "single_release"},
    {"content": "She really woke up and decided to end the discography debate.", "category": "single_release"},
    {"content": "The bridge alone is worth the whole three minutes.", "category": "single_release"},

    # 13. Box office rekoru
    {"content": "Theaters are not dead, people just needed something worth showing up for.", "category": "box_office"},
    {"content": "These numbers don't lie. This one's a genuine phenomenon.", "category": "box_office"},
    {"content": "Opening weekend like this means the sequel is already greenlit somewhere.", "category": "box_office"},

    # 14. Cast değişikliği
    {"content": "Big shoes to fill but honestly kind of an inspired choice.", "category": "casting_change"},
    {"content": "Replacing the original lead is either bold or reckless, we'll find out soon.", "category": "casting_change"},
    {"content": "This casting news just split the fandom right down the middle.", "category": "casting_change"},

    # 15. Konser/turne duyurusu
    {"content": "Already mentally preparing for the ticket war.", "category": "tour_announcement"},
    {"content": "The setlist rumors alone are going to break the internet before the tour even starts.", "category": "tour_announcement"},
    {"content": "Bank account already crying and the dates haven't even dropped yet.", "category": "tour_announcement"},

    # 16. Belgesel/biyografi anonsu
    {"content": "This is either going to be a masterpiece or a pr exercise. No middle ground.", "category": "documentary"},
    {"content": "Finally getting the real story instead of the headlines version.", "category": "documentary"},
    {"content": "Curious how much they actually let slip versus what gets left on the cutting room floor.", "category": "documentary"},

    # 17. Sosyal medya draması
    {"content": "The replies under this are more entertaining than the actual drama.", "category": "social_drama"},
    {"content": "Popcorn emoji is doing a lot of work in this comment section right now.", "category": "social_drama"},
    {"content": "Screenshots are already being saved for the inevitable apology tour.", "category": "social_drama"},

    # 18. Yıldönümü (albüm/film)
    {"content": "Years later and it still holds up better than half of what's out now.", "category": "anniversary"},
    {"content": "This aged like fine wine while the rest of that era didn't.", "category": "anniversary"},
    {"content": "Hard to believe it's been this long, feels like it just came out.", "category": "anniversary"},

    # 19. Yeni sezon/finale teaser
    {"content": "That ten second clip alone has the whole fandom in theories.", "category": "teaser"},
    {"content": "They showed us nothing and somehow everything at once.", "category": "teaser"},
    {"content": "The way they cut the teaser right before the reveal is just cruel.", "category": "teaser"},

    # 20. Streaming numarası rekoru
    {"content": "Streams still climbing. The chart is just a formality at this point.", "category": "streaming_record"},
    {"content": "Numbers like this don't happen by accident.", "category": "streaming_record"},
    {"content": "At this rate it breaks the record before the weekend even ends.", "category": "streaming_record"},

    # 21. Kırmızı halı outfit
    {"content": "This is the moment. Every other look this season is just a warmup.", "category": "red_carpet"},
    {"content": "Stylist deserves a raise after this one.", "category": "red_carpet"},
    {"content": "Best dressed conversation is officially over after this look.", "category": "red_carpet"},

    # 22. Remake/reboot duyurusu
    {"content": "Cautiously optimistic but mostly just cautious.", "category": "remake"},
    {"content": "The original set the bar this high, hope they remember that.", "category": "remake"},
    {"content": "Half excited half terrified, the usual reboot feeling.", "category": "remake"},

    # 23. Podcast/röportaj alıntısı
    {"content": "Saying this out loud takes more courage than people realize.", "category": "interview_quote"},
    {"content": "This quote is going to be screenshotted for the next decade.", "category": "interview_quote"},
    {"content": "The way she just said that so casually like it wasn't a headline.", "category": "interview_quote"},

    # 24. Yeni iş birliği (collab)
    {"content": "Genuinely nobody asked for this and yet it might be exactly what we needed.", "category": "collaboration"},
    {"content": "The fact that this took this long to happen is the real crime.", "category": "collaboration"},
    {"content": "This collab on paper sounds chaotic but might actually work.", "category": "collaboration"},

    # 25. Hastalık/sağlık haberi
    {"content": "Sending strength. Take all the time you need.", "category": "health_news"},
    {"content": "Hoping for a full and fast recovery, the world needs more of this person.", "category": "health_news"},
    {"content": "Health comes first always. Wishing nothing but the best.", "category": "health_news"},

    # 26. Evlilik/nişan haberi
    {"content": "Congratulations to the both of them. Genuinely wholesome news for once.", "category": "engagement"},
    {"content": "The ring alone is its own headline.", "category": "engagement"},
    {"content": "Wishing them nothing but happiness, this is the good kind of news.", "category": "engagement"},

    # 27. Yapım iptali
    {"content": "This is the kind of decision that ages badly in hindsight.", "category": "cancellation"},
    {"content": "Cancelled too soon, as always.", "category": "cancellation"},
    {"content": "The fanbase did everything right and it still wasn't enough. Brutal.", "category": "cancellation"},

    # 28. Easter egg / detay yakalama
    {"content": "The way nobody noticed this until now is wild.", "category": "easter_egg"},
    {"content": "This detail just recontextualized the entire scene.", "category": "easter_egg"},
    {"content": "Rewatching everything immediately after seeing this.", "category": "easter_egg"},

    # 29. Konser iptali/erteleme
    {"content": "Disappointing but health and safety always come first.", "category": "show_postponed"},
    {"content": "Hope this means an even better show when it's rescheduled.", "category": "show_postponed"},
    {"content": "Refund or reschedule, either way hoping everything's okay.", "category": "show_postponed"},

    # 30. Yıl sonu/best-of listesi
    {"content": "This list is either correct or actively trying to start a fight, hard to tell.", "category": "best_of_list"},
    {"content": "No way this isn't on here, this needs a recount.", "category": "best_of_list"},
    {"content": "Half of this list is robbery but the other half nailed it.", "category": "best_of_list"},
]


def seed():
    print(f"Toplam {len(EXAMPLES)} örnek eklenecek\n")
    success = 0
    failed = 0

    for i, ex in enumerate(EXAMPLES, 1):
        try:
            embedding_response = openai_client.embeddings.create(
                model="text-embedding-3-small",
                input=ex["content"]
            )
            embedding = embedding_response.data[0].embedding

            supabase.table("reply_examples").insert({
                "content": ex["content"],
                "like_count": 0,
                "category": ex["category"],
                "source_tweet_context": "seed_data",
                "embedding": embedding
            }).execute()

            print(f"[{i}/{len(EXAMPLES)}] OK — ({ex['category']}) {ex['content'][:50]}...")
            success += 1
            time.sleep(0.3)

        except Exception as e:
            print(f"[{i}/{len(EXAMPLES)}] HATA — {e}")
            failed += 1

    print(f"\nTamamlandı. Başarılı: {success}, Hatalı: {failed}")


if __name__ == "__main__":
    seed()
