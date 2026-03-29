import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    API_ID: int = int(os.getenv("API_ID", 0))
    API_HASH: str = os.getenv("API_HASH", "")

    MAX_QUEUE_SIZE: int = int(os.getenv("MAX_QUEUE_SIZE", 50))
    MAX_DURATION: int = int(os.getenv("MAX_DURATION", 600))
    VOTE_SKIP_PERCENT: int = int(os.getenv("VOTE_SKIP_PERCENT", 51))
    DOWNLOADS_DIR: str = os.getenv("DOWNLOADS_DIR", "./downloads")

    @classmethod
    def validate(cls):
        missing = []
        if not cls.BOT_TOKEN:
            missing.append("BOT_TOKEN")
        if not cls.API_ID:
            missing.append("API_ID")
        if not cls.API_HASH:
            missing.append("API_HASH")
        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                "Copy .env.example → .env and fill in your credentials."
            )
