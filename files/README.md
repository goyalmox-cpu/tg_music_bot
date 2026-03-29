# 🎵 TG Music Bot

A feature-rich Telegram music bot with **YouTube search**, **collaborative queue**, and **vote-skip** — built with Pyrogram + PyTgCalls + yt-dlp.

---

## ✨ Features

| Feature | Detail |
|---|---|
| 🔍 Search | `/search` shows top 5 results as clickable buttons |
| ▶️ Play | `/play <name or URL>` — direct play or add to queue |
| 📋 Queue | Per-group queue, up to 50 songs |
| 🗳 Vote Skip | Democratic skipping — configurable % threshold |
| ⏭ Force Skip | Admin-only instant skip |
| 🔂 Loop | Loop current track |
| 🔁 Loop Queue | Loop the entire queue |
| 🔀 Shuffle | Randomise the queue |
| 🗑 Remove | Remove any track by position |
| 👥 Collab | Everyone in the voice chat can add songs & vote |

---

## 🛠 Requirements

- Python 3.10+
- FFmpeg installed on your system (`sudo apt install ffmpeg` or `brew install ffmpeg`)
- A Telegram account (for MTProto/PyTgCalls)

---

## 🚀 Setup

### 1. Clone & install

```bash
git clone <repo>
cd tgmusicbot
pip install -r requirements.txt
```

### 2. Get credentials

| Credential | Where to get it |
|---|---|
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) → /newbot |
| `API_ID` + `API_HASH` | [my.telegram.org](https://my.telegram.org) → API Development Tools |

> ⚠️ **Important:** PyTgCalls requires MTProto credentials (`API_ID` + `API_HASH`), not just the bot token. This is what allows the bot to join voice chats.

### 3. Configure

```bash
cp .env.example .env
# Edit .env with your credentials
nano .env
```

### 4. Run

```bash
python bot.py
```

On first run, Pyrogram will ask you to log in with your phone number (one-time only — creates a `music_bot.session` file).

---

## 📋 All Commands

### Playback
| Command | Description |
|---|---|
| `/play <song>` | Play or add to queue |
| `/search <query>` | Search YouTube with a results picker |
| `/np` | Show now playing |
| `/pause` | Pause |
| `/resume` | Resume |
| `/skip` | Vote to skip (admin = instant skip) |
| `/forceskip` | Force skip (admin only) |
| `/stop` | Stop and clear queue (admin only) |

### Queue
| Command | Description |
|---|---|
| `/queue` or `/q` | Show the current queue |
| `/remove <pos>` | Remove track at position |
| `/shuffle` | Shuffle the queue |
| `/clear` | Clear upcoming tracks |
| `/loop` | Toggle loop current track 🔂 |
| `/loopqueue` | Toggle loop entire queue 🔁 |

---

## 🗳 Vote Skip

By default, **51% of listeners** need to `/skip` for the track to be skipped. Change this via `VOTE_SKIP_PERCENT` in `.env`.

Admins always skip immediately with `/skip` or `/forceskip`.

---

## ⚙️ Configuration

All settings live in `.env`:

```env
BOT_TOKEN=...         # from @BotFather
API_ID=...            # from my.telegram.org
API_HASH=...          # from my.telegram.org

MAX_QUEUE_SIZE=50     # max songs in queue per group
MAX_DURATION=600      # max song duration in seconds (default: 10 min)
VOTE_SKIP_PERCENT=51  # % of listeners needed to vote-skip
DOWNLOADS_DIR=./downloads
```

---

## 📁 Project Structure

```
tgmusicbot/
├── bot.py                  # Entry point
├── config.py               # Settings loader
├── requirements.txt
├── .env.example
├── core/
│   ├── youtube.py          # yt-dlp search & download
│   ├── queue.py            # Per-group queue manager
│   └── player.py           # PyTgCalls voice chat engine
├── handlers/
│   ├── play.py             # /play, /search, /np
│   ├── queue_cmds.py       # /queue, /remove, /shuffle, /loop…
│   ├── controls.py         # /skip, /forceskip, /pause, /resume, /stop
│   └── misc.py             # /start, /help
└── utils/
    └── formatting.py       # Message templates
```

---

## 🐳 Running with Docker (optional)

```dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "bot.py"]
```

```bash
docker build -t tgmusicbot .
docker run --env-file .env tgmusicbot
```

---

## 🔑 Important Notes

1. **Voice chats only work in groups/supergroups** — not private chats.
2. The bot must be **an admin** in the group to join voice chats.
3. An active **voice chat must already be started** in the group before the bot can join (someone opens a voice chat, then `/play`).
4. Downloaded audio files accumulate in `./downloads/` — clean them up periodically or add a cron job.
