"""
Handlers: /play, /search, /np, inline button callbacks for search results.
"""

from __future__ import annotations

from pyrogram import Client, filters
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from config import Config
from core.player import play_or_queue
from core.queue import get_queue
from core.youtube import Track, get_track_info, search_youtube
from utils.formatting import now_playing_text, queued_text, search_results_text


# ── /play ─────────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("play") & filters.group)
async def cmd_play(client: Client, message: Message):
    query = " ".join(message.command[1:]).strip()
    if not query:
        await message.reply("Usage: /play `<song name or YouTube URL>`")
        return

    status_msg = await message.reply("🔍 Searching…")

    info = await get_track_info(query)

    if not info:
        await status_msg.edit("❌ No results found. Try a different query.")
        return

    if info.get("error") == "too_long":
        m, s = divmod(info["duration"], 60)
        max_m = Config.MAX_DURATION // 60
        await status_msg.edit(
            f"❌ Track is too long ({m}m {s}s). Max allowed: {max_m} minutes."
        )
        return

    user = message.from_user
    track = Track(
        title=info["title"],
        url=info["url"],
        duration=info["duration"],
        thumbnail=info.get("thumbnail", ""),
        video_id=info["video_id"],
        requested_by=user.id,
        requested_by_name=user.first_name,
    )

    started, pos = await play_or_queue(message.chat.id, track)
    queue = get_queue(message.chat.id)

    if started:
        await status_msg.edit(
            now_playing_text(track, queue.loop, queue.loop_queue),
            disable_web_page_preview=True,
        )
    else:
        await status_msg.edit(
            queued_text(track, pos),
            disable_web_page_preview=True,
        )


# ── /search ───────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("search") & filters.group)
async def cmd_search(client: Client, message: Message):
    query = " ".join(message.command[1:]).strip()
    if not query:
        await message.reply("Usage: /search `<song name>`")
        return

    status_msg = await message.reply("🔍 Searching YouTube…")
    results = await search_youtube(query)

    if not results:
        await status_msg.edit("❌ No results found.")
        return

    # Store results temporarily via callback data (video_id only)
    buttons = []
    for i, r in enumerate(results, 1):
        label = f"{i}. {r['title'][:40]}{'…' if len(r['title']) > 40 else ''}"
        buttons.append([InlineKeyboardButton(label, callback_data=f"play:{r['video_id']}")])

    buttons.append([InlineKeyboardButton("❌ Cancel", callback_data="search:cancel")])

    await status_msg.edit(
        search_results_text(results),
        reply_markup=InlineKeyboardMarkup(buttons),
        disable_web_page_preview=True,
    )


# ── Callback: pick a search result ───────────────────────────────────────────

@Client.on_callback_query(filters.regex(r"^play:(.+)$"))
async def cb_pick_track(client: Client, cq: CallbackQuery):
    video_id = cq.matches[0].group(1)
    url = f"https://www.youtube.com/watch?v={video_id}"

    await cq.answer("⏳ Fetching track info…")
    await cq.message.edit_reply_markup(None)  # remove buttons immediately

    info = await get_track_info(url)
    if not info or info.get("error"):
        await cq.message.edit("❌ Couldn't load that track. Try again.")
        return

    user = cq.from_user
    track = Track(
        title=info["title"],
        url=info["url"],
        duration=info["duration"],
        thumbnail=info.get("thumbnail", ""),
        video_id=info["video_id"],
        requested_by=user.id,
        requested_by_name=user.first_name,
    )

    started, pos = await play_or_queue(cq.message.chat.id, track)
    queue = get_queue(cq.message.chat.id)

    if started:
        await cq.message.edit(
            now_playing_text(track, queue.loop, queue.loop_queue),
            disable_web_page_preview=True,
        )
    else:
        await cq.message.edit(
            queued_text(track, pos),
            disable_web_page_preview=True,
        )


@Client.on_callback_query(filters.regex(r"^search:cancel$"))
async def cb_cancel_search(client: Client, cq: CallbackQuery):
    await cq.answer("Cancelled.")
    await cq.message.delete()


# ── /np ───────────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("np") & filters.group)
async def cmd_np(client: Client, message: Message):
    queue = get_queue(message.chat.id)
    if not queue.current:
        await message.reply("📭 Nothing is playing right now. Use /play to start!")
        return
    await message.reply(
        now_playing_text(queue.current, queue.loop, queue.loop_queue),
        disable_web_page_preview=True,
    )
