from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://sadew509.github.io",
        "http://localhost:3000",
        "http://127.0.0.1:5500",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExtractRequest(BaseModel):
    url: str
    format: str = "mp4"

@app.get("/")
def root():
    return {"status": "ok", "service": "auralink-api"}

@app.post("/extract")
def extract_media(req: ExtractRequest):
    is_audio = req.format.lower() == "mp3"
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "format": "bestaudio/best" if is_audio else "best[ext=mp4]/best",
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(req.url, download=False)
            download_url = info.get("url")
            if not download_url and info.get("formats"):
                download_url = info["formats"][-1].get("url")
            if not download_url:
                raise ValueError("Direct media URL not returned")
            return {
                "title": info.get("title"),
                "download_url": download_url,
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
