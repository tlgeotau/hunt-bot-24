from datetime import datetime
import os
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

load_dotenv(override=True)

config: dict = {
    "DISCORD_TOKEN": os.environ["DISCORD_TOKEN"],
    "DATABASE_URL": os.environ["DATABASE_URL"],
    "HINT_CHANNEL_ID": int(os.environ["HINT_CHANNEL_ID"]),
    "CHALLENGE_CHANNEL_ID": int(os.environ["CHALLENGE_CHANNEL_ID"]),
    "ADMIN_CHANNEL_ID": int(os.environ["ADMIN_CHANNEL_ID"]),
    "VICTOR_ROLE_ID": int(os.environ["VICTOR_ROLE_ID"]),
    "VICTOR_TEXT_CHANNEL_ID": int(os.environ["VICTOR_TEXT_CHANNEL_ID"]),
    "EXEC_ID": int(os.environ["EXEC_ID"]),
    "HUNT_START_TIME": datetime(
        2024, 12, 14, 12, 15, 00, tzinfo=ZoneInfo("Australia/Sydney")
    ),
    "VV_ROLE_ID": 1217654330912411659,
}
