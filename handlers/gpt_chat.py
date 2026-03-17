import logging
from html import escape

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from keyboards.inline import gpt_keyboard, main_menu
from services.openai_service import ask_gpt
from states.state import GptStates

router = Router()
logger = logging.getLogger(__name__)

GPT_SYSTEM_PROMPT = (
    "Ты умный и дружелюбный ИИ-ассистент. "
    "Отвечай четко и по делу. "
    "Отвечай на том языке, на котором написан запрос."
)


@router.message(Command("gpt"))
async def cmd_gpt(message: Message, state: FSMContext) -> None:
    await state.set_state(GptStates.chatting)
    await state.update_data(history=[])

    caption = (
        "Режим ChatGPT\n\n"
        "Напиши любой вопрос — я отвечу.\n"
        "Контекст диалога сохраняется.\n"
        "Нажми «Закончить», чтобы выйти."
    )

    try:
        photo = FSInputFile("images/gpt.png")
        await message.answer_photo(
            photo=photo,
            caption=caption,
            reply_markup=gpt_keyboard(),
        )
    except Exception as exc:
        logger.error("Не удалось отправить фото GPT: %s", exc)
        await message.answer(caption, reply_markup=gpt_keyboard())


@router.message(GptStates.chatting, F.text)
async def cmd_gpt_message(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    history = data.get("history", [])

    await message.bot.send_chat_action(
        chat_id=message.chat.id,
        action=ChatAction.TYPING,
    )

    history.append({"role": "user", "content": message.text})
    response = await ask_gpt(
        user_message=message.text,
        system_prompt=GPT_SYSTEM_PROMPT,
        history=history[:-1],
    )
    history.append({"role": "assistant", "content": response})

    if len(history) > 20:
        history = history[-20:]

    await state.update_data(history=history)
    await message.answer(escape(response), reply_markup=gpt_keyboard())


@router.callback_query(F.data == "gpt:stop")
async def on_gpt_stop(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer("Выхожу из режима ChatGPT")

    try:
        await callback.message.edit_caption(caption="Режим ChatGPT завершен")
    except Exception:
        await callback.message.edit_text(
            text="Режим ChatGPT завершен",
            reply_markup=main_menu(),
        )
