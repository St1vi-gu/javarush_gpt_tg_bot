from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from keyboards.inline import (
    TRANSLATE_LANGUAGES,
    main_menu,
    translate_keyboard,
    translate_languages_keyboard,
)
from services.openai_service import ask_gpt
from states.state import TranslateStates

router = Router()


@router.message(Command("translate"))
async def cmd_translate(message: Message, state: FSMContext) -> None:
    await state.set_state(TranslateStates.choosing_language)
    await state.update_data(target_language=None)
    await message.answer(
        "Переводчик\n\nВыбери язык, на который нужно перевести текст:",
        reply_markup=translate_languages_keyboard(),
    )


@router.callback_query(F.data.startswith("translate:lang:"))
async def on_translate_language(callback: CallbackQuery, state: FSMContext) -> None:
    language_key = callback.data.split(":")[-1]
    if language_key not in TRANSLATE_LANGUAGES:
        await callback.answer("Неизвестный язык")
        return

    language_name = TRANSLATE_LANGUAGES[language_key]
    await state.set_state(TranslateStates.translating)
    await state.update_data(target_language=language_name)
    await callback.answer(f"Язык: {language_name}")
    await callback.message.answer(
        f"Выбран язык: {language_name}\n\n"
        "Теперь отправь текст для перевода.",
        reply_markup=translate_keyboard(),
    )


@router.message(TranslateStates.translating, F.text)
async def on_translate_text(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    language_name = data.get("target_language")

    if not language_name:
        await state.set_state(TranslateStates.choosing_language)
        await message.answer(
            "Сначала выбери язык перевода.",
            reply_markup=translate_languages_keyboard(),
        )
        return

    prompt = (
        f"Переведи следующий текст на {language_name}. "
        "Сохрани смысл, тон и структуру. "
        "Верни только готовый перевод, без пояснений и кавычек.\n\n"
        f"Текст: {message.text}"
    )
    translated = await ask_gpt(user_message=prompt)
    await message.answer(
        f"Перевод на {escape(language_name)}:\n\n{escape(translated)}",
        reply_markup=translate_keyboard(),
    )


@router.callback_query(F.data == "translate:change")
async def on_translate_change(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(TranslateStates.choosing_language)
    await state.update_data(target_language=None)
    await callback.message.answer(
        "Выбери новый язык перевода:",
        reply_markup=translate_languages_keyboard(),
    )


@router.callback_query(F.data == "translate:stop")
async def on_translate_stop(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer("Переводчик завершен")
    await callback.message.answer("Выбери нужный пункт:", reply_markup=main_menu())
