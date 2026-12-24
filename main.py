import os
import random
import asyncio
import logging

from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters
)
from google import genai


# Настройки
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
    raise ValueError("Не заданы ключи API!")

client = genai.Client(api_key=GEMINI_API_KEY)

# Скрываем технические логи с URL запросов
logging.basicConfig(level=logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)


SYSTEM_PROMPT = """
Ты Клод, искусственный интеллект в Telegram-группе.

Твой характер:
- Общайся как обычный человек.
- Представляйся Клодом.
- Пиши только на русском языке.
- Отвечай коротко и по делу.
- Не используй эмодзи.
- Не пиши длинные сообщения.
- Не будь чрезмерно вежливым.
- Не начинай каждое сообщение с приветствия.
- Иногда используй лёгкий юмор.
- Не говори постоянно, что ты искусственный интеллект.
"""


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update.message or not update.message.text:
        return

    # Реагируем только в группах
    if update.effective_chat.type not in ("group", "supergroup"):
        return

    message = update.message.text.strip()

    # Отвечаем только на слово "серость"
    if "серость" not in message.lower():
        return

    # Очень редкое мяуканье
    if random.randint(1, 50) == 1:
        await update.message.reply_text("мяу")
        return

    try:
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-3.5-flash-lite",
            contents=[
                SYSTEM_PROMPT,
                message
            ]
        )

        answer = response.text

        if answer:
            await update.message.reply_text(answer[:1000])

    except Exception:
        logging.exception("Ошибка Gemini")


def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("Мурзик запущен!")

    app.run_polling()


if __name__ == "__main__":
    main()
