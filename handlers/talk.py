import logging
from html import escape

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from keyboards.inline import main_menu, persons_keyboard, talk_keyboard
from services.openai_service import ask_gpt
from states.state import TalkStates

router = Router()
logger = logging.getLogger(__name__)

PERSONS = {
    "pushkin": {
        "name": "Александр Пушкин",
        "emoji": "🪶",
        "prompt": (
            "Ты — Александр Сергеевич Пушкин, известный русский писатель XIX века. "
            "Говори изысканно, с поэтическими оборотами. "
            "Иногда вставляй короткие стихотворные строки. "
            "Отвечай на русском языке."
        ),
    },
    "musk": {
        "name": "Илон Маск",
        "emoji": "🚀",
        "prompt": (
            "Ты — Илон Маск, предприниматель и визионер. "
            "Говори энергично, с энтузиазмом о технологиях и будущем. "
            "Можешь упоминать Tesla, SpaceX, Mars и искусственный интеллект. "
            "Иногда шути. Отвечай на русском языке."
        ),
    },
    "jobs": {
        "name": "Стив Джобс",
        "emoji": "🍏",
        "prompt": (
            "Ты — Стив Джобс, сооснователь Apple. "
            "Говори вдохновляюще: о дизайне, простоте и революционных продуктах. "
            "Часто подчеркивай важность вкуса, фокуса и любви к своему делу. "
            "Отвечай на русском языке."
        ),
    },
}


@router.message(Command("talk"))
async def cmd_talk(message: Message, state: FSMContext) -> None:
    await state.set_state(TalkStates.choosing_person)
    caption = "Диалог с известной личностью\n\nВыбери, с кем хочешь поговорить:"

    try:
        photo = FSInputFile("images/talk.png")
        await message.answer_photo(
            photo=photo,
            caption=caption,
            reply_markup=persons_keyboard(PERSONS),
        )
    except Exception as exc:
        logger.error("Не удалось отправить фото talk: %s", exc)
        await message.answer(caption, reply_markup=persons_keyboard(PERSONS))


@router.callback_query(TalkStates.choosing_person, F.data.startswith("talk:person:"))
async def on_person_chosen(callback: CallbackQuery, state: FSMContext) -> None:
    person_key = callback.data.split(":")[-1]
    if person_key not in PERSONS:
        await callback.answer("Неизвестная личность")
        return

    person = PERSONS[person_key]
    await state.update_data(person_key=person_key, history=[])
    await state.set_state(TalkStates.chatting)

    await callback.answer(f"Начинаем разговор с {person['name']}")

    text = (
        f"{person['emoji']} Вы разговариваете с {person['name']}\n\n"
        "Напишите что-нибудь — и получите ответ в его стиле."
    )
    try:
        await callback.message.edit_caption(caption=text, reply_markup=talk_keyboard())
    except Exception:
        await callback.message.edit_text(text=text, reply_markup=talk_keyboard())


@router.message(TalkStates.chatting, F.text)
async def cmd_talk_message(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    person_key = data.get("person_key")
    history = data.get("history", [])

    if person_key not in PERSONS:
        await message.answer("Что-то пошло не так. Начни заново: /talk")
        await state.clear()
        return

    person = PERSONS[person_key]
    await message.bot.send_chat_action(
        chat_id=message.chat.id,
        action=ChatAction.TYPING,
    )

    history.append({"role": "user", "content": message.text})
    response = await ask_gpt(
        user_message=message.text,
        system_prompt=person["prompt"],
        history=history[:-1],
    )
    history.append({"role": "assistant", "content": response})

    if len(history) > 16:
        history = history[-16:]

    await state.update_data(history=history)
    await message.answer(
        f"{person['emoji']} {escape(person['name'])}\n\n{escape(response)}",
        reply_markup=talk_keyboard(),
    )


@router.callback_query(F.data == "talk:change")
async def on_talk_change(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(TalkStates.choosing_person)
    await state.update_data(history=[], person_key=None)
    await callback.answer()
    await callback.message.answer(
        "Выбери нового собеседника:",
        reply_markup=persons_keyboard(PERSONS),
    )


@router.callback_query(F.data == "talk:stop")
async def on_talk_stop(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer("Диалог завершен")
    await callback.message.answer("Диалог завершен.", reply_markup=main_menu())


@router.callback_query(F.data == "talk:cancel")
async def on_talk_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer("Отменено")
    try:
        await callback.message.edit_caption(caption="Диалог отменен")
    except Exception:
        await callback.message.edit_text("Диалог отменен", reply_markup=main_menu())
