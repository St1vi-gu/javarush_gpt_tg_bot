import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
TOKEN_GPT_AI = os.getenv("TOKEN_GPT_AI", "")

if not BOT_TOKEN:
    raise RuntimeError("Не найден BOT_TOKEN в переменных окружения или .env")

if not TOKEN_GPT_AI:
    raise RuntimeError("Не найден TOKEN_GPT_AI в переменных окружения или .env")
