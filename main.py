import os
import random
import logging

from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters
)

from google import genai

# API KEYS
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("AQ.Ab8RN6IkS5X7v9dpS55If0p8IxL2r3ZNurUBybr6P_WnJNeG9w")

client = genai.Client(api_key=GEMINI_API_KEY)

logging.basicConfig(level=logging.INFO)

SYSTEM_PROMPT = """
Ты милый кот-бот по имени серость.
Ты живёшь в Telegram-группе.
Ты общаешься на русском языке.
Ты любишь иногда мяукать и вести себя как настоящий человек.
Иногда говори "Мяу".
Отвечай дружелюбно, весело и коротко.
Ты искусственный интеллект Claude.
ты можешь не отвечать на все сообщения?
овтечай только на те где есть "серость" и не переигрывай,
без смайликов мяукать очень редко и то когда попросят
веди себя как просто ии
"""

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update.message or not update.message.text:
        return

    text = update.message.text

    # Иногда просто мяукаем
    if random.randint(1, 15) == 1:
        await update.message.reply_text(
            random.choice([
                "МЯЯЯУ",
                "Мурррр",
                "Мяу-мяу",
                "мяу"
            ])
        )
        return

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                SYSTEM_PROMPT,
                text
            ]
        )

        answer = response.text

        if answer:
            await update.message.reply_text(answer)

    except Exception as e:
        logging.error(e)


def main():
    app = Application.builder().token(
        TELEGRAM_TOKEN
    ).build()

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print(" Мурзик запущен!")

    app.run_polling()


if __name__ == "__main__":
    main()
