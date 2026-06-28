import os
import logging
from datetime import time
import pytz

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ── Конфиг ────────────────────────────────────────────────────────────────────
TOKEN    = os.environ.get("BOT_TOKEN", "8898431410:AAHci1iVB0kOA6OhehHmrQUJaw-xCq_GDzg")
CHAT_ID  = int(os.environ.get("CHAT_ID", "1826076818"))
REMIND_H = int(os.environ.get("REMIND_HOUR",   "2"))   # 02:00 МСК = 10:00 по местному
REMIND_M = int(os.environ.get("REMIND_MINUTE", "0"))
TIMEZONE = os.environ.get("TIMEZONE", "Europe/Moscow")
# ──────────────────────────────────────────────────────────────────────────────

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

PRAISE_MESSAGES = [
    "Умница, Маргоша! 🌟 Таблетки приняты, день начат правильно!",
    "Вот это дракося молодец! 🐉🎉 Давление под контролем!",
    "Маргошенька, ты лучшая! ❤️ Так держать!",
    "Дракоша справилась! 🐉💪 Горжусь тобой!",
    "Солнышко, умница! ☀️ Здоровье важнее всего, и ты это знаешь!",
    "Маргоша — красавица и отличница! 🌸🎉 Таблетки выпиты!",
    "Вот это я понимаю — ответственная дракося! 🐉✨",
    "Любимая, молодец! ❤️ Продолжай в том же духе!",
    "Дракош, ты супер! 🐉🌟 Давление скажет тебе спасибо!",
    "Маргошка, отлично! 🎊 Теперь можно покорять день!",
    "Так держать, солнышко! ☀️ Ты заботишься о себе — и это прекрасно!",
    "Дракоша-Маргоша справилась с утренней миссией! 🐉💊✅",
    "Умница моя! 🌸 Таблетки выпиты, здоровье на страже!",
    "Маргошенька, я тобой горжусь! ❤️ Вот так каждый день — и всё будет хорошо!",
    "Дракося победила! 🐉🏆 Гипертония сегодня не пройдёт!",
]

_reminder_count = [0]
_praise_count   = [0]


def next_message(lst: list, counter: list) -> str:
    msg = lst[counter[0] % len(lst)]
    counter[0] += 1
    return msg


async def send_reminder(context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [[InlineKeyboardButton("Выпила 💊", callback_data="pill_taken")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    text = next_message(PILL_MESSAGES, _reminder_count)
    await context.bot.send_message(
        chat_id=CHAT_ID,
        text=text,
        reply_markup=reply_markup,
    )
    logger.info("Напоминание отправлено в chat_id=%s", CHAT_ID)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    if query.data == "pill_taken":
        praise = next_message(PRAISE_MESSAGES, _praise_count)
        await query.edit_message_text(text=praise)
        logger.info("Подтверждение получено")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    await update.message.reply_text(
        f"Бот запущен! ✅\n"
        f"Твой Chat ID: <code>{chat_id}</code>\n"
        f"Напоминания приходят в 02:00 МСК (10:00 по местному)",
        parse_mode="HTML",
    )


async def test(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Команда /test — отправляет пробное напоминание прямо сейчас."""
    await send_reminder(context)


def main() -> None:
    tz = pytz.timezone(TIMEZONE)
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("test", test))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.job_queue.run_daily(
        send_reminder,
        time=time(hour=REMIND_H, minute=REMIND_M, tzinfo=tz),
        name="daily_pill_reminder",
    )

    logger.info("Бот запущен. Напоминание каждый день в 02:00 МСК (10:00 местное)")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
