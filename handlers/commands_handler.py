from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from data.topics import TOPICS
from handlers.random_fact import send_random_fact
from handlers.talk import PERSONS
from keyboards.inline import (
    main_menu,
    persons_keyboard,
    recommendation_categories_keyboard,
    topics_keyboard,
    translate_languages_keyboard,
)
from states.state import QuizStates, RecommendationStates, TalkStates, TranslateStates

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    keyboard = main_menu()
    await message.answer(
        f"Привет, {message.from_user.first_name or 'Пользователь'}!\n\n"
        "Я бот с ChatGPT. Выбери, что тебя интересует:",
        reply_markup=keyboard,
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Команды:\n\n"
        "/start — главное меню\n"
        "/random — случайный факт\n"
        "/gpt — диалог с ChatGPT\n"
        "/talk — диалог с известной личностью\n"
        "/quiz — квиз\n"
        "/translate — переводчик\n"
        "/recommend — рекомендации по фильмам, книгам и музыке\n"
        "/help — это сообщение"
    )


@router.callback_query(F.data == "menu:random")
async def on_menu_random(callback: CallbackQuery) -> None:
    await callback.answer()
    await send_random_fact(callback.message)


@router.callback_query(F.data == "menu:gpt")
async def on_menu_gpt(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer("Напиши /gpt, чтобы войти в режим ChatGPT.")


@router.callback_query(F.data == "menu:talk")
async def on_menu_talk(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(TalkStates.choosing_person)
    await callback.answer()
    await callback.message.answer(
        "Выбери, с кем хочешь поговорить:",
        reply_markup=persons_keyboard(PERSONS),
    )


@router.callback_query(F.data == "menu:quiz")
async def on_menu_quiz(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(QuizStates.choosing_topic)
    await callback.answer()
    await callback.message.answer(
        "Выбери тему квиза:",
        reply_markup=topics_keyboard(TOPICS),
    )


@router.callback_query(F.data == "menu:translate")
async def on_menu_translate_entry(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(TranslateStates.choosing_language)
    await callback.answer()
    await callback.message.answer(
        "Выбери язык перевода:",
        reply_markup=translate_languages_keyboard(),
    )


@router.callback_query(F.data == "menu:recommend")
async def on_menu_recommend_entry(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(RecommendationStates.choosing_category)
    await callback.answer()
    await callback.message.answer(
        "Выбери категорию рекомендаций:",
        reply_markup=recommendation_categories_keyboard(),
    )
