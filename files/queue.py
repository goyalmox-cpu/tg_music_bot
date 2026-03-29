"""
Per-group queue manager.
Each group has its own Queue instance stored in a dict keyed by chat_id.
Thread-safe via asyncio — no locks needed since we're single-threaded async.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Optional

from config import Config
from core.youtube import Track


@dataclass
class Queue:
    chat_id: int
    tracks: deque[Track] = field(default_factory=deque)
    current: Optional[Track] = None
    loop: bool = False           # loop current track
    loop_queue: bool = False     # loop entire queue
    # vote-skip: set of user_ids who voted
    vote_skip_voters: set[int] = field(default_factory=set)

    # ── Basic operations ──────────────────────────────────────────────────────

    def add(self, track: Track) -> int:
        """Append track. Returns queue position (1-indexed, 0 = playing now)."""
        if len(self.tracks) >= Config.MAX_QUEUE_SIZE:
            raise OverflowError(
                f"Queue is full ({Config.MAX_QUEUE_SIZE} songs max). "
                "Use /skip or /stop to make room."
            )
        self.tracks.append(track)
        return len(self.tracks)  # position in queue

    def next(self) -> Optional[Track]:
        """Pop and return the next track, respecting loop modes."""
        if self.loop and self.current:
            return self.current  # replay same

        if self.loop_queue and self.current:
            self.tracks.append(self.current)  # put at end

        if not self.tracks:
            self.current = None
            return None

        self.current = self.tracks.popleft()
        self.vote_skip_voters.clear()
        return self.current

    def remove(self, position: int) -> Track:
        """Remove track at 1-indexed position from upcoming queue."""
        if position < 1 or position > len(self.tracks):
            raise IndexError(f"No track at position {position}.")
        track_list = list(self.tracks)
        removed = track_list.pop(position - 1)
        self.tracks = deque(track_list)
        return removed

    def shuffle(self):
        import random
        track_list = list(self.tracks)
        random.shuffle(track_list)
        self.tracks = deque(track_list)

    def clear(self):
        self.tracks.clear()
        self.current = None
        self.vote_skip_voters.clear()

    # ── Vote skip ─────────────────────────────────────────────────────────────

    def vote_skip(self, user_id: int, listener_count: int) -> tuple[bool, int, int]:
        """
        Register a vote-skip. Returns (should_skip, votes_so_far, votes_needed).
        listener_count = number of users in voice chat.
        """
        self.vote_skip_voters.add(user_id)
        votes = len(self.vote_skip_voters)
        needed = max(1, round(listener_count * Config.VOTE_SKIP_PERCENT / 100))
        return votes >= needed, votes, needed

    # ── Display ───────────────────────────────────────────────────────────────

    def format_queue(self) -> str:
        lines = []
        if self.current:
            loop_tag = " 🔂" if self.loop else ""
            lines.append(
                f"▶️ **Now Playing**{loop_tag}\n"
                f"   [{self.current.title}]({self.current.url}) "
                f"`{self.current.duration_str}` — {self.current.requested_by_name}"
            )
        if not self.tracks:
            if not self.current:
                return "📭 Queue is empty. Use /play to add songs!"
            lines.append("\n📭 No tracks in queue.")
        else:
            lq_tag = " 🔁" if self.loop_queue else ""
            lines.append(f"\n📋 **Up Next**{lq_tag} ({len(self.tracks)} tracks)\n")
            for i, t in enumerate(self.tracks, 1):
                lines.append(
                    f"  `{i}.` [{t.title}]({t.url}) "
                    f"`{t.duration_str}` — {t.requested_by_name}"
                )
                if i >= 10:
                    remaining = len(self.tracks) - 10
                    if remaining:
                        lines.append(f"  _…and {remaining} more_")
                    break
        return "\n".join(lines)


# ── Global registry ───────────────────────────────────────────────────────────

_queues: dict[int, Queue] = {}


def get_queue(chat_id: int) -> Queue:
    if chat_id not in _queues:
        _queues[chat_id] = Queue(chat_id=chat_id)
    return _queues[chat_id]


def delete_queue(chat_id: int):
    _queues.pop(chat_id, None)
