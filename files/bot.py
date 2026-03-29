"""
Entry point — wires everything together and starts the bot.

Run:
    python bot.py
"""

import asyncio
import os
import sys

from pyrogram import Client
from pytgcalls import idle

# ── Validate config early ─────────────────────────────────────────────────────
from config import Config

try:
    Config.validate()
except ValueError as e:
    print(f"❌ Configuration error:\n{e}")
    sys.exit(1)

# ── Import all handlers so decorators register ────────────────────────────────
import handlers.misc       # noqa: F401
import handlers.play       # noqa: F401
import handlers.queue_cmds # noqa: F401
import handlers.controls   # noqa: F401

from core.player import init_call


async def main():
    os.makedirs(Config.DOWNLOADS_DIR, exist_ok=True)

    # Pyrogram client (MTProto — required for PyTgCalls)
    app = Client(
        name="music_bot",
        api_id=Config.API_ID,
        api_hash=Config.API_HASH,
        bot_token=Config.BOT_TOKEN,
    )

    # PyTgCalls (voice chat engine)
    call = init_call(app)

    print("🚀 Starting Music Bot…")
    await app.start()
    await call.start()

    me = await app.get_me()
    print(f"✅ Logged in as @{me.username} ({me.first_name})")
    print(f"   Max queue size : {Config.MAX_QUEUE_SIZE}")
    print(f"   Max duration   : {Config.MAX_DURATION // 60} min")
    print(f"   Vote-skip at   : {Config.VOTE_SKIP_PERCENT}% of listeners")
    print("\nBot is running. Press Ctrl+C to stop.\n")

    await idle()

    print("🛑 Shutting down…")
    await app.stop()


if __name__ == "__main__":
    asyncio.run(main())
