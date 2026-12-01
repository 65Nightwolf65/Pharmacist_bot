
import os
import asyncio
import random
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Bot

TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = int(os.environ["CHAT_ID"])

WORKER_URL = "https://pill-reminder.ske-sakh.workers.dev"

PILL_MESSAGES = [
    "Доброе утро, Маргоша! ☀️ Таблеточки ждут тебя 💊",
    "Дракоша, просыпайся! 🐉 Пора выпить таблетки от давления 💊",
    "Привет, солнышко! ☀️ Не забудь про таблетки — они скучают 💊",
    "Маргоша, доброе утро! 💛 Таблетки от давления — первым делом 💊",
    "Дракося, подъём! 🐉 Время для таблеток, не откладывай 💊",
    "Доброе утро, любимая! ❤️ Выпей таблеточку — я проверю 😄💊",
    "Эй, Дракоша-Маргоша! 🐉☀️ Давление само себя не победит — таблетки! 💊",
    "Маргошенька, с добрым утром! 🌸 Таблетки от гипертонии ждут тебя 💊",
    "Солнышко, проснулась? ☀️ Первое дело — выпить таблетки! 💊",
    "Дракош, привет! 🐉 Не забудь про таблетки, пожалуйста 💊",
    "Любимая, доброе утро! 🌅 Один маленький глоточек воды и таблетка — и день начат правильно 💊",
    "Маргоша, вставай-вставай! ☀️ Таблетки не выпьют себя сами 😄💊",
    "Дракося, с добрым утром! 🐉💛 Выпей таблетки — это важно, я напоминаю с любовью 💊",
    "Привет, моя Маргошечка! 🌸 Пора принять таблетки от давления 💊",
    "Дракоша, не прячься под одеялом! 🐉 Сначала таблетки, потом всё остальное 💊",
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

    # Удаляем предыдущее напоминание или подтверждение
    await asyncio.to_thread(
        worker_request,
        {"action": "prepare"}
    )

    text = random.choice(PILL_MESSAGES)
    keyboard = [[
        InlineKeyboardButton("Выпила 💊", callback_data="pill_taken")
    ]]

    # Отправляем новое напоминание
    message = await bot.send_message(
        chat_id=CHAT_ID,
        text=text,
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

    # Сохраняем ID отправленного сообщения в Cloudflare KV
    await asyncio.to_thread(
        worker_request,
        {
            "action": "remember",
            "message_id": message.message_id,
        }
    )

    print(f"Отправлено: {text}")
    print(f"ID сообщения: {message.message_id}")


if __name__ == "__main__":
    asyncio.run(main())
