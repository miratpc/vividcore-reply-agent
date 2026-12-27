import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class ReplyExample(BaseModel):
    content: str
    like_count: int = 0
    category: str
    source_tweet_context: str = ""


class ReplyAction(BaseModel):
    reply_id: int
    action: str  # "approve" (gönderildi olarak işaretle) veya "reject"


@app.get("/replies/pending")
def get_pending_replies():
    result = supabase.table("generated_replies")\
        .select("*, monitored_tweets(content, account_handle, tweet_url, tweet_id)")\
        .eq("status", "pending")\
        .order("created_at", desc=True)\
        .limit(100)\
        .execute()
    return result.data


@app.post("/replies/action")
def reply_action(data: ReplyAction):
    # X API programatik reply'ları kısıtladığı için burada Twitter'a gönderim YOK.
    # Reply'ı sen Twitter'da elle atıyorsun, bu sadece durumu işaretler.
    if data.action == "approve":
        supabase.table("generated_replies")\
            .update({"status": "approved"})\
            .eq("id", data.reply_id)\
            .execute()
        return {"status": "approved"}
    elif data.action == "reject":
        supabase.table("generated_replies")\
            .update({"status": "rejected"})\
            .eq("id", data.reply_id)\
            .execute()
        return {"status": "rejected"}
    return {"status": "error", "message": "bilinmeyen action"}


@app.post("/examples/add")
def add_example(example: ReplyExample):
    embedding_response = openai_client.embeddings.create(
        model="text-embedding-3-small",
        input=example.content
    )
    embedding = embedding_response.data[0].embedding

    supabase.table("reply_examples").insert({
        "content": example.content,
        "like_count": example.like_count,
        "category": example.category,
        "source_tweet_context": example.source_tweet_context,
        "embedding": embedding
    }).execute()

    return {"status": "ok", "message": "Örnek eklendi!"}


@app.get("/examples")
def get_examples():
    result = supabase.table("reply_examples")\
        .select("id, content, like_count, category, source_tweet_context")\
        .order("like_count", desc=True)\
        .execute()
    return result.data


@app.get("/stats")
def get_stats():
    pending = supabase.table("generated_replies").select("id").eq("status", "pending").execute()
    approved = supabase.table("generated_replies").select("id").eq("status", "approved").execute()
    examples = supabase.table("reply_examples").select("id").execute()
    targets = supabase.table("target_accounts").select("id").eq("active", True).execute()

    return {
        "pending_replies": len(pending.data),
        "approved_replies": len(approved.data),
        "total_examples": len(examples.data),
        "active_targets": len(targets.data)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
