"""Small, serverless MVP API for the single-project Vercel deployment.

This intentionally uses in-memory storage. It keeps the product usable while
the persistent database and background scraping services are paused. Vercel
may reset this state when a function instance is recycled.
"""
from datetime import datetime, timezone
import hashlib
import hmac
import os
import secrets
from typing import Dict, List, Optional
from uuid import uuid4

import httpx
from fastapi import FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


app = FastAPI(title="Tiji AI MVP", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

USERS: Dict[str, dict] = {}
TOKENS: Dict[str, str] = {}
JOBS: Dict[str, dict] = {}
POSTS: Dict[str, dict] = {}
GENERATED_CONTENT: Dict[str, dict] = {}


class Credentials(BaseModel):
    email: str
    password: str = Field(min_length=8)
    full_name: Optional[str] = None


class JobCreate(BaseModel):
    channel: str
    content_type: str
    target: str = Field(min_length=1, max_length=200)
    num_posts: int = Field(default=10, ge=1, le=100)


class ContentRequest(BaseModel):
    post_ids: List[str] = Field(min_length=1, max_length=10)
    tone: str = "professional"
    length: str = "medium"
    include_hashtags: bool = True
    include_emojis: bool = True


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def password_digest(password: str, salt: Optional[bytes] = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 120_000)
    return f"{salt.hex()}${digest.hex()}"


def password_matches(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split("$", 1)
    candidate = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), 120_000
    ).hex()
    return hmac.compare_digest(candidate, digest_hex)


def token_for(user_id: str) -> str:
    token = secrets.token_urlsafe(32)
    TOKENS[token] = user_id
    return token


def current_user(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    user_id = TOKENS.get(authorization.removeprefix("Bearer ").strip())
    user = USERS.get(user_id or "")
    if not user:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    return user


def response_user(user: dict) -> dict:
    return {
        "id": user["id"],
        "email": user["email"],
        "is_active": True,
        "full_name": user.get("full_name"),
    }


def auth_response(user: dict) -> dict:
    return {
        "access_token": token_for(user["id"]),
        "token_type": "bearer",
        "user_id": user["id"],
        "email": user["email"],
    }


def make_demo_posts(job: dict) -> List[dict]:
    samples = [
        f"What {job['target']} teaches us about building an audience that keeps coming back.",
        f"The most interesting trend around {job['target']} is consistency, not luck.",
        f"A simple idea from {job['channel']}: create value first, then invite the conversation.",
        f"People are paying attention to {job['target']} because the story feels authentic.",
        f"The next wave of social content will reward useful, human ideas over empty noise.",
    ]
    posts = []
    for index, text in enumerate(samples[: min(job["num_posts"], len(samples))]):
        post_id = str(uuid4())
        post = {
            "id": post_id,
            "job_id": job["id"],
            "user_id": job["user_id"],
            "channel": job["channel"],
            "post_url": f"https://example.com/{job['channel'].lower()}/{post_id}",
            "text": text,
            "author": job["target"],
            "likes": 120 + index * 47,
            "comments": 12 + index * 5,
            "shares": 4 + index,
            "views": 800 + index * 300,
            "engagement_score": round(18.5 - index * 1.3, 2),
            "sentiment": "positive",
            "hashtags": ["content", "marketing", job["target"].replace(" ", "")],
            "created_at": now(),
            "is_duplicate": False,
        }
        POSTS[post_id] = post
        posts.append(post)
    return posts


async def gemini_generate(prompt: str) -> Optional[str]:
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
    if not api_key:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "systemInstruction": {
            "parts": [{"text": "You are an expert social media content writer."}]
        },
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.8, "maxOutputTokens": 500},
    }
    async with httpx.AsyncClient(timeout=45) as client:
        response = await client.post(url, params={"key": api_key}, json=payload)
        response.raise_for_status()
        data = response.json()
    return "".join(
        part.get("text", "")
        for part in data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    ).strip() or None


@app.get("/")
async def root():
    return {"message": "Tiji AI MVP API", "status": "online"}


@app.get("/health")
async def health():
    return {"status": "healthy", "mode": "vercel-mvp"}


@app.get("/api")
@app.get("/api/health")
async def api_health():
    return {"status": "healthy", "mode": "vercel-mvp"}


@app.post("/api/v1/auth/register", status_code=status.HTTP_201_CREATED)
async def register(credentials: Credentials):
    email = credentials.email.strip().lower()
    if email in (user["email"] for user in USERS.values()):
        raise HTTPException(status_code=400, detail="Email already registered")
    user = {
        "id": str(uuid4()),
        "email": email,
        "full_name": credentials.full_name,
        "password_hash": password_digest(credentials.password),
    }
    USERS[user["id"]] = user
    return auth_response(user)


@app.post("/api/v1/auth/login")
async def login(credentials: Credentials):
    email = credentials.email.strip().lower()
    user = next((item for item in USERS.values() if item["email"] == email), None)
    if not user or not password_matches(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return auth_response(user)


@app.get("/api/v1/jobs/")
async def list_jobs(authorization: Optional[str] = Header(default=None)):
    user = current_user(authorization)
    jobs = [job for job in JOBS.values() if job["user_id"] == user["id"]]
    jobs.sort(key=lambda job: job["created_at"], reverse=True)
    return {"jobs": jobs, "total": len(jobs)}


@app.post("/api/v1/jobs/", status_code=status.HTTP_201_CREATED)
async def create_job(job_data: JobCreate, authorization: Optional[str] = Header(default=None)):
    user = current_user(authorization)
    job = {
        "id": str(uuid4()),
        "user_id": user["id"],
        "channel": job_data.channel,
        "content_type": job_data.content_type,
        "target": job_data.target.strip().lstrip("@#"),
        "num_posts": job_data.num_posts,
        "status": "completed",
        "created_at": now(),
        "completed_at": now(),
        "error_message": None,
        "total_posts_scraped": 0,
    }
    posts = make_demo_posts(job)
    job["total_posts_scraped"] = len(posts)
    JOBS[job["id"]] = job
    return job


@app.get("/api/v1/jobs/{job_id}")
async def get_job(job_id: str, authorization: Optional[str] = Header(default=None)):
    user = current_user(authorization)
    job = JOBS.get(job_id)
    if not job or job["user_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/api/v1/posts/")
async def list_posts(job_id: Optional[str] = None, authorization: Optional[str] = Header(default=None)):
    user = current_user(authorization)
    posts = [post for post in POSTS.values() if post["user_id"] == user["id"]]
    if job_id:
        posts = [post for post in posts if post["job_id"] == job_id]
    posts.sort(key=lambda post: post["engagement_score"], reverse=True)
    return {"posts": posts, "total": len(posts)}


@app.post("/api/v1/content/generate", status_code=status.HTTP_201_CREATED)
async def generate_content(request: ContentRequest, authorization: Optional[str] = Header(default=None)):
    user = current_user(authorization)
    posts = [
        POSTS[post_id]
        for post_id in request.post_ids
        if post_id in POSTS and POSTS[post_id]["user_id"] == user["id"]
    ]
    if not posts:
        raise HTTPException(status_code=404, detail="No posts found")
    samples = "\n".join(f"- {post['text']}" for post in posts)
    hashtags = sorted({tag for post in posts for tag in post["hashtags"]})[:5]
    prompt = f"""Create one original social media post from these examples:
{samples}
Tone: {request.tone}
Length: {request.length}
Include emojis: {request.include_emojis}
Include hashtags: {request.include_hashtags}
Suggested hashtags: {', '.join('#' + tag for tag in hashtags)}
Return only the finished post."""
    generated = await gemini_generate(prompt)
    if not generated:
        generated = posts[0]["text"]
        if request.include_hashtags:
            generated += " " + " ".join(f"#{tag}" for tag in hashtags[:3])
    content = {
        "id": str(uuid4()),
        "user_id": user["id"],
        "original_post_ids": request.post_ids,
        "generated_text": generated,
        "tone": request.tone,
        "length": request.length,
        "engagement_prediction": round(
            sum(post["engagement_score"] for post in posts) / len(posts) * 1.2, 2
        ),
        "sentiment": "positive",
        "hashtags": hashtags if request.include_hashtags else [],
        "created_at": now(),
    }
    GENERATED_CONTENT[content["id"]] = content
    return content


@app.get("/api/v1/content/")
async def list_content(authorization: Optional[str] = Header(default=None)):
    user = current_user(authorization)
    content = [item for item in GENERATED_CONTENT.values() if item["user_id"] == user["id"]]
    content.sort(key=lambda item: item["created_at"], reverse=True)
    return {"content": content, "total": len(content)}
