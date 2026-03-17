from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from keyboards.inline import (
    RECOMMEND_CATEGORIES,
    main_menu,
    recommendation_categories_keyboard,
    recommendation_keyboard,
)
from services.openai_service import ask_gpt
from states.state import RecommendationStates

router = Router()

CATEGORY_GENRE_TEXT = {
    "movies": "фильмов",
    "books": "книг",
    "music": "музыки",
}


async def generate_recommendation(category_key: str, genre: str, disliked: list[str]) -> tuple[str, str]:
    category_name = RECOMMEND_CATEGORIES[category_key]
    disliked_text = ", ".join(disliked) if disliked else "ничего"
    prompt = (
        f"Ты рекомендательный ассистент. Подбери 1 рекомендацию в категории {category_name}. "
        f"Жанр или пожелание пользователя: {genre}. "
        f"Не предлагай вот это: {disliked_text}. "
        "Ответь строго в формате:\n"
        "Название: <название>\n"
        "Почему: <2-3 коротких предложения, почему это подходит>.\n"
        "Без нумерации, без дополнительных разделов."
    )
    response = await ask_gpt(user_message=prompt)

    title = ""
    reason = response.strip()
    for line in response.splitlines():
        if line.lower().startswith("название:"):
            title = line.split(":", 1)[1].strip()
        elif line.lower().startswith("почему:"):
            reason = line.split(":", 1)[1].strip()

    if not title:
        first_line = response.splitlines()[0].strip() if response.splitlines() else "Новая рекомендация"
        title = first_line[:120]
        reason = "\n".join(response.splitlines()[1:]).strip() or response.strip()

    return title, reason


@router.message(Command("recommend"))
async def cmd_recommend(message: Message, state: FSMContext) -> None:
    await state.set_state(RecommendationStates.choosing_category)
    await state.update_data(category_key=None, genre=None, disliked=[], current_title=None)
    await message.answer(
        "Рекомендации\n\nВыбери категорию: фильмы, книги или музыка.",
        reply_markup=recommendation_categories_keyboard(),
    )


@router.callback_query(F.data.startswith("recommend:category:"))
async def on_recommend_category(callback: CallbackQuery, state: FSMContext) -> None:
    category_key = callback.data.split(":")[-1]
    if category_key not in RECOMMEND_CATEGORIES:
        await callback.answer("Неизвестная категория")
        return

    await state.set_state(RecommendationStates.waiting_for_genre)
    await state.update_data(category_key=category_key, genre=None, disliked=[], current_title=None)
    await callback.answer(f"Категория: {RECOMMEND_CATEGORIES[category_key]}")
    await callback.message.answer(
        f"Выбрано: {RECOMMEND_CATEGORIES[category_key]}\n\n"
        f"Теперь напиши жанр или настроение для {CATEGORY_GENRE_TEXT[category_key]}.",
    )


@router.message(RecommendationStates.waiting_for_genre, F.text)
async def on_recommend_genre(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    category_key = data.get("category_key")
    if category_key not in RECOMMEND_CATEGORIES:
        await state.set_state(RecommendationStates.choosing_category)
        await message.answer(
            "Сначала выбери категорию.",
            reply_markup=recommendation_categories_keyboard(),
        )
        return

    genre = message.text.strip()
    title, reason = await generate_recommendation(category_key, genre, disliked=[])
    await state.set_state(RecommendationStates.showing_recommendation)
    await state.update_data(genre=genre, disliked=[], current_title=title)
    await message.answer(
        f"{RECOMMEND_CATEGORIES[category_key]}\n"
        f"Жанр: {escape(genre)}\n\n"
        f"Рекомендация: {escape(title)}\n\n"
        f"{escape(reason)}",
        reply_markup=recommendation_keyboard(),
    )


@router.callback_query(F.data == "recommend:dislike")
async def on_recommend_dislike(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    category_key = data.get("category_key")
    genre = data.get("genre")
    disliked = data.get("disliked", [])
    current_title = data.get("current_title")

    if category_key not in RECOMMEND_CATEGORIES or not genre:
        await state.set_state(RecommendationStates.choosing_category)
        await callback.answer()
        await callback.message.answer(
            "Начни заново: выбери категорию.",
            reply_markup=recommendation_categories_keyboard(),
        )
        return

    if current_title and current_title not in disliked:
        disliked.append(current_title)

    title, reason = await generate_recommendation(category_key, genre, disliked=disliked)
    await state.update_data(disliked=disliked, current_title=title)
    await callback.answer("Подбираю другой вариант")
    await callback.message.answer(
        f"Понял, исключаю: {escape(current_title or 'текущий вариант')}\n\n"
        f"Новая рекомендация: {escape(title)}\n\n"
        f"{escape(reason)}",
        reply_markup=recommendation_keyboard(),
    )


@router.callback_query(F.data == "recommend:stop")
async def on_recommend_stop(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer("Рекомендации завершены")
    await callback.message.answer("Выбери нужный пункт:", reply_markup=main_menu())
