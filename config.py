"""
price-tracker / config.py
"""
import os
from dotenv import load_dotenv

load_dotenv()

WA_TOKEN      = os.getenv("WA_TOKEN", "")
WA_PHONE_ID   = os.getenv("WA_PHONE_ID", "")
NOTIFY_NUMBER = os.getenv("NOTIFY_NUMBER", "")        # your WhatsApp number to receive alerts
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 3600))  # seconds between checks (default 1h)
