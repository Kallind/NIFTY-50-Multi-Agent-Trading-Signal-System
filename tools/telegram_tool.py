"""Telegram delivery tool using python-telegram-bot."""

import asyncio
import os
from pathlib import Path
from crewai.tools import tool
import telegram


def _get_bot():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN not set in .env")
    return telegram.Bot(token=token)


def _chat_id():
    cid = os.getenv("TELEGRAM_CHAT_ID", "")
    if not cid:
        raise ValueError("TELEGRAM_CHAT_ID not set in .env")
    return cid


async def _send_text(message: str):
    bot = _get_bot()
    await bot.send_message(
        chat_id=_chat_id(),
        text=message,
        parse_mode="HTML",
    )


async def _send_photo(photo_path: str, caption: str):
    bot = _get_bot()
    with open(photo_path, "rb") as f:
        await bot.send_photo(
            chat_id=_chat_id(),
            photo=f,
            caption=caption[:1024],   # Telegram caption limit
            parse_mode="HTML",
        )


@tool("Send Telegram Alert with Chart")
def send_telegram_alert(message: str, photo_path: str = "") -> str:
    """
    Send a trading signal alert to Telegram.
    If photo_path is provided and the file exists, sends it as a photo with message as caption.
    Otherwise sends text only.
    Returns 'OK' on success or an error string.
    """
    try:
        if photo_path and Path(photo_path).exists():
            asyncio.run(_send_photo(photo_path, message))
        else:
            asyncio.run(_send_text(message))
        return "OK"
    except Exception as e:
        return f"Telegram error: {e}"
