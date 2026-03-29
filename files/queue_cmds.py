"""
Handlers: /queue, /remove, /shuffle, /loop, /loopqueue, /clear
"""

from __future__ import annotations

from pyrogram import Client, filters
from pyrogram.types import Message

from core.queue import get_queue


# ── /queue ────────────────────────────────────────────────────────────────────

@Client.on_message(filters.command(["queue", "q"]) & filters.group)
async def cmd_queue(client: Client, message: Message):
    queue = get_queue(message.chat.id)
    text = queue.format_queue()
    await message.reply(text, disable_web_page_preview=True)


# ── /remove ───────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("remove") & filters.group)
async def cmd_remove(client: Client, message: Message):
    args = message.command[1:]
    if not args or not args[0].isdigit():
        await message.reply("Usage: /remove `<position>` (see /queue for positions)")
        return

    pos = int(args[0])
    queue = get_queue(message.chat.id)

    try:
        removed = queue.remove(pos)
        await message.reply(
            f"🗑 Removed **{removed.title}** from position {pos}.",
            disable_web_page_preview=True,
        )
    except IndexError as e:
        await message.reply(f"❌ {e}")


# ── /shuffle ──────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("shuffle") & filters.group)
async def cmd_shuffle(client: Client, message: Message):
    queue = get_queue(message.chat.id)
    if not queue.tracks:
        await message.reply("📭 Queue is empty — nothing to shuffle.")
        return
    queue.shuffle()
    await message.reply("🔀 Queue shuffled!")


# ── /loop ─────────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("loop") & filters.group)
async def cmd_loop(client: Client, message: Message):
    queue = get_queue(message.chat.id)
    queue.loop = not queue.loop
    if queue.loop:
        queue.loop_queue = False  # mutually exclusive
    state = "enabled 🔂" if queue.loop else "disabled"
    await message.reply(f"Loop current track: **{state}**")


# ── /loopqueue ────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("loopqueue") & filters.group)
async def cmd_loopqueue(client: Client, message: Message):
    queue = get_queue(message.chat.id)
    queue.loop_queue = not queue.loop_queue
    if queue.loop_queue:
        queue.loop = False  # mutually exclusive
    state = "enabled 🔁" if queue.loop_queue else "disabled"
    await message.reply(f"Loop entire queue: **{state}**")


# ── /clear ────────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("clear") & filters.group)
async def cmd_clear(client: Client, message: Message):
    queue = get_queue(message.chat.id)
    count = len(queue.tracks)
    queue.tracks.clear()
    await message.reply(
        f"🗑 Cleared {count} track(s) from the queue. "
        "Current track will finish playing."
    )
