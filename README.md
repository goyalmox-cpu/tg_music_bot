# 🎵 TG Music Bot

> A collaborative Telegram music bot with YouTube search, shared queue, and vote-skip — built with **Pyrogram + PyTgCalls + yt-dlp**.

---

## 📦 Stack

| Library | Role |
|---|---|
| [Pyrogram](https://docs.pyrogram.org/) | Telegram MTProto client + bot framework |
| [PyTgCalls](https://pytgcalls.github.io/) | Voice chat streaming engine |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | YouTube search & audio download |
| FFmpeg | Audio encoding/transcoding |

---

## ✨ Features

- 🔍 **Search** — `/search` returns top 5 YouTube results as inline buttons
- ▶️ **Play** — `/play <name or URL>` plays instantly or queues up
- 📋 **Queue** — per-group queue with up to 50 songs, with position tracking
- 🗳 **Vote Skip** — democratic skip system; configurable % threshold
- ⏭ **Force Skip** — admin-only instant skip
- 🔂 **Loop** — loop the current track
- 🔁 **Loop Queue** — loop the entire queue
- 🔀 **Shuffle** — randomise the queue
- 🗑 **Remove** — remove any track by its queue position
- 👥 **Collab** — anyone in the voice chat can add songs, vote, and manage the queue

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.10+
- FFmpeg — install via:
  ```bash
  # Linux
  sudo apt install ffmpeg

  # macOS
  brew install ffmpeg
  ```

### 2. Clone & install

```bash
git clone https://github.com/yourname/tgmusicbot
cd tgmusicbot
pip install -r requirements.txt
```

### 3. Get your credentials

| Credential | Where |
|---|---|
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) → `/newbot` |
| `API_ID` | [my.telegram.org](https://my.telegram.org) → API Development Tools |
| `API_HASH` | same page as above |

> ⚠️ PyTgCalls needs `API_ID` + `API_HASH` (MTProto) in addition to the bot token — this is what allows the bot to join and stream into voice chats.

### 4. Configure

```bash
cp .env.example .env
nano .env   # fill in your credentials
```

### 5. Run

```bash
python bot.py
```

On **first run**, Pyrogram will ask for your phone number to create a session file (`music_bot.session`). This is a one-time step.

---

## ⚙️ Configuration

All settings are set via the `.env` file:

```env
# Required
BOT_TOKEN=your_bot_token
API_ID=123456
API_HASH=your_api_hash

# Optional (shown with defaults)
MAX_QUEUE_SIZE=50       # max songs per group queue
MAX_DURATION=600        # max track length in seconds (600 = 10 min)
VOTE_SKIP_PERCENT=51    # % of listeners needed to pass a vote-skip
DOWNLOADS_DIR=./downloads
```

---

## 📋 Commands

### Playback

| Command | Description |
|---|---|
| `/play <song or URL>` | Play now or add to queue |
| `/search <query>` | Search YouTube; pick from results |
| `/np` | Show what's currently playing |
| `/pause` | Pause playback |
| `/resume` | Resume playback |
| `/skip` | Vote to skip (admins skip instantly) |
| `/forceskip` | Force skip — admin only |
| `/stop` | Stop & clear queue — admin only |

### Queue

| Command | Description |
|---|---|
| `/queue` or `/q` | Show the full queue |
| `/remove <position>` | Remove a track by its queue position |
| `/shuffle` | Shuffle upcoming tracks |
| `/clear` | Clear all upcoming tracks |
| `/loop` | Toggle 🔂 loop current track |
| `/loopqueue` | Toggle 🔁 loop entire queue |

---

## 🗳 Vote Skip

By default, **51% of listeners** must `/skip` for the track to be force-skipped. Adjust this with `VOTE_SKIP_PERCENT` in `.env`.

- Admins skip instantly with `/skip` or `/forceskip`
- Regular users vote — the bot tracks votes and announces when the threshold is hit

---

## 📁 Project Structure

```
tgmusicbot/
├── bot.py                  # Entry point — wires everything together
├── config.py               # .env loader and validation
├── requirements.txt
├── .env.example
│
├── core/
│   ├── youtube.py          # yt-dlp: search, track info, download
│   ├── queue.py            # Per-group queue, loop, shuffle, vote-skip
│   └── player.py           # PyTgCalls: join, stream, skip, pause
│
├── handlers/
│   ├── play.py             # /play, /search, /np + inline callbacks
│   ├── controls.py         # /skip, /forceskip, /pause, /resume, /stop
│   ├── queue_cmds.py       # /queue, /remove, /shuffle, /loop, /clear
│   └── misc.py             # /start, /help
│
└── utils/
    └── formatting.py       # Reusable message templates
```

---

## 🐳 Docker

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

## ⚠️ Important Notes

1. **Groups only** — voice chats only work in groups and supergroups, not DMs.
2. **Bot must be admin** — the bot needs admin rights to join voice chats.
3. **Start a voice chat first** — someone in the group must open a voice chat before the bot can join. Then use `/play`.
4. **Downloads accumulate** — audio files are cached in `./downloads/`. Clean them up periodically or add a cron job.

---

## 📄 License

MIT — do whatever you want with it.
