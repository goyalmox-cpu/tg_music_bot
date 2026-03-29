"""
Handlers: /skip, /forceskip, /pause, /resume, /stop
Includes vote-skip logic for collaborative groups.
"""

from __future__ import annotations

from pyrogram import Client, filters
from pyrogram.enums import ChatMemberStatus
from pyrogram.types import Message

from core.player import get_listener_count, pause, resume, skip, stop
from core.queue import get_queue


# ── Helper: check admin ───────────────────────────────────────────────────────

async def _is_admin(client: Client, chat_id: int, user_id: int) -> bool:
    try:
        member = await client.get_chat_member(chat_id, user_id)
        return member.status in (
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER,
        )
    except Exception:
        return False


# ── /skip (vote-skip) ─────────────────────────────────────────────────────────

@Client.on_message(filters.command("skip") & filters.group)
async def cmd_skip(client: Client, message: Message):
    queue = get_queue(message.chat.id)

    if not queue.current:
        await message.reply("📭 Nothing is playing.")
        return

    # Admins skip immediately
    if await _is_admin(client, message.chat.id, message.from_user.id):
        next_track = await skip(message.chat.id)
        if next_track:
            await message.reply(
                f"⏭ Skipped. Now playing: **{next_track.title}**",
                disable_web_page_preview=True,
            )
        else:
            await message.reply("⏹ Queue ended. Leaving voice chat.")
        return

    # Regular users → vote skip
    listener_count = await get_listener_count(message.chat.id)
    should_skip, votes, needed = queue.vote_skip(
        message.from_user.id, listener_count
    )

    if message.from_user.id in queue.vote_skip_voters and votes == 1:
        pass  # First vote — fall through to status message

    if should_skip:
        next_track = await skip(message.chat.id)
        if next_track:
            await message.reply(
                f"🗳 Vote passed ({votes}/{needed})! "
                f"Now playing: **{next_track.title}**",
                disable_web_page_preview=True,
            )
        else:
            await message.reply(f"🗳 Vote passed ({votes}/{needed})! Queue ended.")
    else:
        await message.reply(
            f"🗳 Skip vote: **{votes}/{needed}** votes needed. "
            f"({needed - votes} more needed)"
        )


# ── /forceskip (admin only) ───────────────────────────────────────────────────

@Client.on_message(filters.command("forceskip") & filters.group)
async def cmd_forceskip(client: Client, message: Message):
    if not await _is_admin(client, message.chat.id, message.from_user.id):
        await message.reply("⛔ Only admins can force skip.")
        return

    queue = get_queue(message.chat.id)
    if not queue.current:
        await message.reply("📭 Nothing is playing.")
        return

    next_track = await skip(message.chat.id)
    if next_track:
        await message.reply(
            f"⏭ Force skipped. Now playing: **{next_track.title}**",
            disable_web_page_preview=True,
        )
    else:
        await message.reply("⏹ Queue ended. Leaving voice chat.")


# ── /pause ────────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("pause") & filters.group)
async def cmd_pause(client: Client, message: Message):
    ok = await pause(message.chat.id)
    if ok:
        await message.reply("⏸ Paused. Use /resume to continue.")
    else:
        await message.reply("❌ Couldn't pause. Is something playing?")


# ── /resume ───────────────────────────────────────────────────────────────────

@Client.on_message(filters.command("resume") & filters.group)
async def cmd_resume(client: Client, message: Message):
    ok = await resume(message.chat.id)
    if ok:
        await message.reply("▶️ Resumed!")
    else:
        await message.reply("❌ Couldn't resume. Is something paused?")


# ── /stop (admin only) ────────────────────────────────────────────────────────

@Client.on_message(filters.command("stop") & filters.group)
async def cmd_stop(client: Client, message: Message):
    if not await _is_admin(client, message.chat.id, message.from_user.id):
        await message.reply("⛔ Only admins can stop the bot.")
        return

    await stop(message.chat.id)
    await message.reply("⏹ Stopped and cleared queue. Bye! 👋")
