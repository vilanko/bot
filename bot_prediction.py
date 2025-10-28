

import logging
from telegram.ext import ApplicationBuilder, CommandHandler
from openai import OpenAI
import random
import time
from telegram import InputFile

seed = random.randint(1, 10000)


# ------------------ CONFIG ------------------
# 🔴 Replace these with your actual keys from BotFather and OpenAI!
OPENAI_API_KEY="..."
TELEGRAM_TOKEN="..."



# === SETUP ===
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

client = OpenAI(api_key=OPENAI_API_KEY)
# === CONFIG ===
ALLOWED_CHAT_IDS = [-1002932053174]  # сюда вставь chat_id своих групп

def is_allowed(chat_id):
    return int(chat_id) in ALLOWED_CHAT_IDS

# FUNCTIONS THAT CHECK FOR TRIGGER WORDS AND POSTS A MESSAGE
TRIGGER_USER_ID = 1878086211   # 👈 ID человека, которого отслеживаем
TRIGGER_WORDS = [ #PUT YOUR TRIGGER WORDS HERE
    r"margin", r"marg", r"pnl", r"p&l", r"profit", r"loss",
    r"short", r"шорт"
]

REPLY_MESSAGE = "YOUR MESSAGE HERE"  # 👈 сообщение, которое будет писать бот


async def trigger_reply(update, context):
    user_id = update.effective_user.id
    text = update.message.text.lower() if update.message and update.message.text else ""

    # Проверяем: это нужный человек?
    if user_id != TRIGGER_USER_ID:
        return

    # Проверяем: есть ли триггерное слово в сообщении
    if any(word in text for word in TRIGGER_WORDS):
        await update.message.reply_text(REPLY_MESSAGE)


# === HANDLERS ===
async def card(update, context):
    chat_id = update.effective_chat.id
    if not is_allowed(chat_id):
        await update.message.reply_text("🚫 Этот чат не имеет доступа к боту.")
        return

    try:
        # Случайная карта
        card_index = random.randint(0, len(TAROT_CARDS) - 1)
        card = TAROT_CARDS[card_index]

        # Случайное положение
        position = random.choice(["upright", "reversed"])
        description = card[position]

        # Путь к картинке
        image_path = f"/home/...{card_index + 1}.png"

        # Отправка картинки с подписью
        with open(image_path, "rb") as f:
            await update.message.reply_photo(
                photo=InputFile(f),
                caption=f"{card['name']} ({'Прямое' if position == 'upright' else 'Перевёрнутое'})\n\n{description}"
            )
    except Exception as e:
        logger.error(f"Ошибка при выдаче карты: {e}")
        await update.message.reply_text("⚠️ Ошибка при выдаче карты. Попробуй ещё раз.")

async def predict(update, context):
    chat_id = update.effective_chat.id
    if not is_allowed(chat_id):
        await update.message.reply_text("🚫 Этот чат не имеет доступа к боту.")
        return

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Ты — метаироничный гадатель-эджлорд без фильтров. "
                    "Можешь быть жёстким, саркастичным, материться, оскорблять, "
                    "выдавать абсурд и чёрный юмор, или внезапно быть милым и наивным. "
                    "Предсказания должны звучать как смесь панка, шута и оракула. "
                    "Никаких годов, дат или банальной эзотерики."},
                {"role": "user", "content":
                    "Вот примеры предсказаний, на которые нужно ориентироваться по стилю:\n\n"
                        "EXAMPLES"
                        "Теперь придумай НОВОЕ короткое предсказание (максимум 150 символов), в том же стиле, но не повторяй примеры."
                }
            ],
            max_tokens=60,
            temperature=1.2,
            top_p=0.9
        )
        text = response.choices[0].message.content.strip()
        await update.message.reply_text(text)
    except Exception as e:
        logger.error(f"OpenAI error: {e}")
        await update.message.reply_text("⚠️ Ошибка при генерации предсказания.")




async def start(update, context):
    await update.message.reply_text("Привет, я бот-предсказатель! Напиши /predict, чтобы получить предсказание или /card, чтобы получить карту дня. ")

# === MAIN ===
def main():
    while True:
        try:
            app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

            app.add_handler(CommandHandler("start", start))
            app.add_handler(CommandHandler("predict", predict))
            app.add_handler(CommandHandler("card", card))


            logger.info("Bot is running...")
            app.run_polling(allowed_updates=["message"])
        except Exception as e:
            logger.error(f"💥 Бот упал с ошибкой: {e}. Перезапуск через 5 секунд...")
            time.sleep(5)  # пауза перед перезапуском

if __name__ == "__main__":
    main()
