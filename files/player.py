"""
Voice-chat player.
Wraps PyTgCalls to join/leave voice chats and stream audio.
One call singleton is shared across the entire bot process.
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Optional

from pytgcalls import PyTgCalls, idle
from pytgcalls.types import AudioPiped, Update
from pytgcalls.types.input_stream import AudioParameters
from pytgcalls.exceptions import (
    AlreadyJoinedError,
    NoActiveGroupCall,
    NotInGroupCallError,
)

from core.queue import Queue, get_queue
from core.youtube import Track, download_audio

if TYPE_CHECKING:
    from pyrogram import Client


# Shared PyTgCalls instance — set up in bot.py after client is created
_call: Optional[PyTgCalls] = None


def init_call(client: "Client") -> PyTgCalls:
    global _call
    _call = PyTgCalls(client)
    _register_handlers()
    return _call


def get_call() -> PyTgCalls:
    if _call is None:
        raise RuntimeError("PyTgCalls not initialised. Call init_call() first.")
    return _call


# ── Internal helpers ──────────────────────────────────────────────────────────

def _register_handlers():
    call = get_call()

    @call.on_stream_end()
    async def on_stream_end(_, update: Update):
        chat_id = update.chat_id
        queue = get_queue(chat_id)
        next_track = queue.next()
        if next_track:
            await _play_track(chat_id, next_track)
        else:
            # Nothing left — leave voice chat
            try:
                await call.leave_group_call(chat_id)
            except Exception:
                pass


async def _play_track(chat_id: int, track: Track):
    """Download if needed and start streaming."""
    call = get_call()
    if not track.is_downloaded:
        await download_audio(track)

    stream = AudioPiped(
        track.file_path,
        AudioParameters.from_quality("high"),
    )
    try:
        await call.join_group_call(chat_id, stream, stream_type=stream)
    except AlreadyJoinedError:
        await call.change_stream(chat_id, stream)


# ── Public API (used by handlers) ─────────────────────────────────────────────

async def play_or_queue(chat_id: int, track: Track) -> tuple[bool, int]:
    """
    Add track to queue. If nothing is playing, start playback immediately.
    Returns (started_now: bool, queue_position: int).
    """
    queue = get_queue(chat_id)
    call = get_call()

    if queue.current is None:
        # Start playing right away — don't go through queue.add
        queue.current = track
        queue.vote_skip_voters.clear()
        asyncio.create_task(download_and_play(chat_id, track))
        return True, 0
    else:
        pos = queue.add(track)
        return False, pos


async def download_and_play(chat_id: int, track: Track):
    """Background task: download → play."""
    try:
        await download_audio(track)
        await _play_track(chat_id, track)
    except Exception as e:
        print(f"[Player] Error playing {track.title}: {e}")


async def skip(chat_id: int) -> Optional[Track]:
    """Skip current track. Returns next track or None."""
    call = get_call()
    queue = get_queue(chat_id)

    next_track = queue.next()
    if next_track:
        asyncio.create_task(download_and_play(chat_id, next_track))
        return next_track
    else:
        try:
            await call.leave_group_call(chat_id)
        except Exception:
            pass
        return None


async def pause(chat_id: int) -> bool:
    try:
        await get_call().pause_stream(chat_id)
        return True
    except Exception:
        return False


async def resume(chat_id: int) -> bool:
    try:
        await get_call().resume_stream(chat_id)
        return True
    except Exception:
        return False


async def stop(chat_id: int):
    queue = get_queue(chat_id)
    queue.clear()
    try:
        await get_call().leave_group_call(chat_id)
    except Exception:
        pass


async def get_listener_count(chat_id: int) -> int:
    """Return approximate number of users listening in the voice chat."""
    try:
        participants = await get_call().get_participants(chat_id)
        # Exclude bots from count
        return sum(1 for p in participants if not p.is_muted_by_admin)
    except Exception:
        return 1  # safe fallback
