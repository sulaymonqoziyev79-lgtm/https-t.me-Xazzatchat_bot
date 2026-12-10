import os
from dataclasses import dataclass, field

def parse_admin_ids(value: str) -> set:
    result = set()
    for item in value.split(","):
        item = item.strip()
        if item:
            try:
                result.add(int(item))
            except ValueError:
                raise ValueError("ADMIN_IDS faqat vergul bilan ajratilgan Telegram raqamli IDlar bo'lsin")
    return result

@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "").strip()
    ai_api_key: str = os.getenv("AI_API_KEY", "").strip()
    ai_base_url: str = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    ai_model: str = os.getenv("AI_MODEL", "gpt-4o-mini").strip()
    database_path: str = os.getenv("DATABASE_PATH", "data/xazzatchat.sqlite3")
    context_limit: int = max(4, min(int(os.getenv("CONTEXT_LIMIT", "12")), 30))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    admin_ids: set = field(default_factory=lambda: parse_admin_ids(os.getenv("ADMIN_IDS", "")))

settings = Settings()
