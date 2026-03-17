from html import escape

from aiogram.enums import ChatAction
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from data.topics import TOPICS
from services.openai_service import ask_gpt


async def generate_question(topic_key: str, topics: dict) -> str:
    topic = topics[topic_key]
    prompt = (
        f"Ты ведущий квиза. Задай один интересный вопрос по теме: {topic['prompt_name']}. "
        "Вопрос должен иметь четкий и однозначный ответ. "
        "Напиши только сам вопрос, без нумерации и без ответа."
    )
    return await ask_gpt(user_message=prompt)


async def check_answer(question: str, user_answer: str) -> tuple[bool, str]:
    prompt = (
        f"Вопрос квиза: {question}\n"
        f"Ответ пользователя: {user_answer}\n\n"
        "Оцени правильность ответа. "
        "Отвечай строго в таком формате.\n"
        "Первая строка: только слово ВЕРНО или только слово НЕВЕРНО.\n"
        "Вторая строка и далее: краткое объяснение (1–2 предложения), "
        "а если ответ неверный — укажи правильный ответ."
    )
    response = await ask_gpt(user_message=prompt)
    lines = response.strip().split("\n")
    first_line = lines[0].strip().upper() if lines else "НЕВЕРНО"
    is_correct = first_line.startswith("ВЕРНО")
    explanation = "\n".join(lines[1:]).strip()

    if not explanation:
        explanation = "Засчитано." if is_correct else "Неправильно."

    return is_correct, explanation


async def send_next_question(message: Message, state: FSMContext, topic_key: str) -> None:
    await message.bot.send_chat_action(
        chat_id=message.chat.id,
        action=ChatAction.TYPING,
    )

    question = await generate_question(topic_key=topic_key, topics=TOPICS)
    await state.update_data(current_question=question)

    data = await state.get_data()
    score = data.get("score", 0)
    total = data.get("total", 0)
    topic_name = TOPICS[topic_key]["name"].strip()

    await message.answer(
        f"Счет: {score}/{total} | Тема: {escape(topic_name)}\n\n"
        f"Вопрос:\n{escape(question)}"
    )
