import os
import asyncio
import random
from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, ContextTypes

TOKEN   = os.environ["BOT_TOKEN"]
CHAT_ID = int(os.environ["CHAT_ID"])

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

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    if query.data == "pill_taken":
        praise = random.choice(PRAISE_MESSAGES)
        await query.edit_message_text(text=praise)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
