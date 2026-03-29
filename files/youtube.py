"""
YouTube search & audio download via yt-dlp.
Returns lightweight dataclasses — no coupling to Telegram objects.
"""

from __future__ import annotations

import asyncio
import os
import re
from dataclasses import dataclass, field
from typing import Optional

import yt_dlp

from config import Config

# Ensure download directory exists
os.makedirs(Config.DOWNLOADS_DIR, exist_ok=True)

YDL_OPTS_SEARCH = {
    "quiet": True,
    "no_warnings": True,
    "extract_flat": True,
    "default_search": "ytsearch5",  # return top 5 results
}

YDL_OPTS_AUDIO = {
    "quiet": True,
    "no_warnings": True,
    "format": "bestaudio/best",
    "outtmpl": os.path.join(Config.DOWNLOADS_DIR, "%(id)s.%(ext)s"),
    "postprocessors": [
        {
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }
    ],
}


@dataclass
class Track:
    title: str
    url: str          # YouTube watch URL
    duration: int     # seconds
    thumbnail: str
    video_id: str
    requested_by: int        # Telegram user_id
    requested_by_name: str
    file_path: str = field(default="")

    @property
    def duration_str(self) -> str:
        m, s = divmod(self.duration, 60)
        h, m = divmod(m, 60)
        if h:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m}:{s:02d}"

    @property
    def is_downloaded(self) -> bool:
        return bool(self.file_path) and os.path.exists(self.file_path)


async def search_youtube(query: str) -> list[dict]:
    """Return up to 5 search results (no download)."""
    loop = asyncio.get_event_loop()

    def _search():
        with yt_dlp.YoutubeDL(YDL_OPTS_SEARCH) as ydl:
            info = ydl.extract_info(f"ytsearch5:{query}", download=False)
            entries = info.get("entries", [])
            results = []
            for e in entries[:5]:
                if not e:
                    continue
                dur = e.get("duration") or 0
                if dur > Config.MAX_DURATION:
                    continue
                results.append(
                    {
                        "title": e.get("title", "Unknown"),
                        "video_id": e.get("id", ""),
                        "url": f"https://www.youtube.com/watch?v={e.get('id', '')}",
                        "duration": dur,
                        "thumbnail": e.get("thumbnail", ""),
                    }
                )
            return results

    return await loop.run_in_executor(None, _search)


async def get_track_info(url_or_query: str) -> Optional[dict]:
    """
    Resolve a YouTube URL or plain search query to a single track dict.
    Returns None if nothing found or duration exceeds limit.
    """
    loop = asyncio.get_event_loop()

    # Detect if it's already a URL
    is_url = re.match(r"https?://", url_or_query)
    search_str = url_or_query if is_url else f"ytsearch1:{url_or_query}"

    def _get():
        with yt_dlp.YoutubeDL({**YDL_OPTS_SEARCH, "extract_flat": False}) as ydl:
            info = ydl.extract_info(search_str, download=False)
            if not info:
                return None
            # If it came back as a playlist/search, grab first entry
            if "entries" in info:
                info = info["entries"][0]
            if not info:
                return None
            dur = info.get("duration") or 0
            if dur > Config.MAX_DURATION:
                return {"error": "too_long", "duration": dur}
            return {
                "title": info.get("title", "Unknown"),
                "video_id": info.get("id", ""),
                "url": f"https://www.youtube.com/watch?v={info.get('id', '')}",
                "duration": dur,
                "thumbnail": info.get("thumbnail", ""),
            }

    return await loop.run_in_executor(None, _get)


async def download_audio(track: Track) -> Track:
    """Download audio for a Track, set file_path, return updated Track."""
    expected = os.path.join(Config.DOWNLOADS_DIR, f"{track.video_id}.mp3")
    if os.path.exists(expected):
        track.file_path = expected
        return track

    loop = asyncio.get_event_loop()

    def _download():
        with yt_dlp.YoutubeDL(YDL_OPTS_AUDIO) as ydl:
            ydl.download([track.url])

    await loop.run_in_executor(None, _download)
    track.file_path = expected
    return track
