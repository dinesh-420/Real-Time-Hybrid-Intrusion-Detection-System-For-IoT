
import os
import requests

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def send_telegram_alert(message):

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[!] Telegram credentials not configured.")
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": (
            "🚨 IoT IDS Alert 🚨\n\n"
            "⚠️ Security Notification\n\n"
            f"🔔 {message}\n\n"
            "🛡️ Real-Time Hybrid Intrusion Detection System"
        )
    }

    try:
        response = requests.post(url, data=payload, timeout=10)
        response.raise_for_status()
        print("[+] Telegram alert sent successfully!")

    except requests.RequestException as e:
        print("[!] Telegram connection error:", e)
