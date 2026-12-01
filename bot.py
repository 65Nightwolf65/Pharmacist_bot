
import os
import asyncio
import random
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Bot

TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = int(os.environ["CHAT_ID"])

WORKER_URL = "https://pill-reminder.ske-sakh.workers.dev"
TIMEZONE = ZoneInfo("Asia/Yakutsk")

MORNING_MESSAGES = [
    "Доброе утро, Маргоша! ☀️ Пора принять Телмисту, 1 таблетку 💊",
    "Дракоша, просыпайся! 🐉 Утренняя миссия: Телмиста, 1 таблетка!",
    "Привет, солнышко! ☀️ Начинаем день с заботы о себе: Телмиста, 1 таблетка ❤️",
    "Маргошенька, доброе утро! 🌸 Тебя ждёт Телмиста, 1 таблетка 💊",
    "Дракося, подъём! 🐉 Пора принять утреннюю Телмисту, 1 таблетку!",
    "Доброе утро, любимая! ❤️ Телмиста, 1 таблетка, и можно покорять этот мир!",
]

EVENING_MESSAGES = [
    "Добрый вечер, Маргоша! 🌙 Вечерняя миссия: магний, 3 капсулы, и 5-HTP, 2 капсулы 💊",
    "Дракоша, день подходит к концу! 🐉 Пора принять магний, 3 капсулы, и 5-HTP, 2 капсулы ❤️",
    "Солнышко, вечерний чек-лист! 🌙 Магний, 3 капсулы; 5-HTP, 2 капсулы. Ты умница!",
    "Маргошенька, время позаботиться о себе перед сном 🌸 Магний, 3 капсулы, и 5-HTP, 2 капсулы!",
    "Дракося, вечерняя миссия начинается! 🐉 Магний, 3 капсулы, 5-HTP, 2 капсулы.",
    "Любимая, пусть вечер будет спокойным ❤️ Не забудь магний, 3 капсулы, и 5-HTP, 2 капсулы.",
]


def worker_request(payload):
    data = json.dumps(payload).encode("utf-8")

    request = Request(
        WORKER_URL,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "PillReminder/1.0",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))

    except HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Worker returned HTTP {e.code}: {error_body}"
        ) from e

    if not result.get("ok"):
        raise RuntimeError(f"Worker error: {result}")

    return result


async def main():
    bot = Bot(token=TOKEN)

    now = datetime.now(TIMEZONE)
    mode = os.environ.get("REMINDER_MODE") or "auto"

    if mode == "morning":
        is_morning = True
    elif mode == "evening":
        is_morning = False
    else:
        is_morning = now.hour < 15

    reminder_type = "morning" if is_morning else "evening"

    if is_morning:
        text = random.choice(MORNING_MESSAGES)
    else:
        text = random.choice(EVENING_MESSAGES)

    # Удаляем предыдущее напоминание или подтверждение
    await asyncio.to_thread(
        worker_request,
        {"action": "prepare"}
    )

    keyboard = [[
        InlineKeyboardButton("Выпила 💊", callback_data="pill_taken")
    ]]

    # Отправляем новое напоминание
    message = await bot.send_message(
        chat_id=CHAT_ID,
        text=text,
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

    # Сохраняем ID сообщения и его тип
    await asyncio.to_thread(
        worker_request,
        {
            "action": "remember",
            "message_id": message.message_id,
            "reminder_type": reminder_type,
        }
    )

    print(f"Режим: {mode}")
    print(f"Тип напоминания: {reminder_type}")
    print(f"Отправлено: {text}")
    print(f"ID сообщения: {message.message_id}")


if __name__ == "__main__":
    asyncio.run(main())
