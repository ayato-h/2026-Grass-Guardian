import os

from dotenv import load_dotenv


load_dotenv()

GITHUB_TOKEN = os.getenv("GRASS_GITHUB_TOKEN")
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
TO_EMAIL = os.getenv("TO_EMAIL")
TIMEZONE = os.getenv("TIMEZONE", "Asia/Tokyo")


def require_config():
    missing = [
        name
        for name, value in {
            "GRASS_GITHUB_TOKEN": GITHUB_TOKEN,
            "GMAIL_ADDRESS": GMAIL_ADDRESS,
            "GMAIL_APP_PASSWORD": GMAIL_APP_PASSWORD,
            "TO_EMAIL": TO_EMAIL,
        }.items()
        if not value
    ]
    if missing:
        raise ValueError("設定が不足しています: " + ", ".join(missing))