import logging
from html import escape

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command
from aiogram.types import CallbackQuery, FSInputFile, Message

from keyboards.inline import main_menu, random_keyboard
from services.openai_service import ask_gpt

router = Router()
logger = logging.getLogger(__name__)

FACT_PROMPT = (
    "Расскажи один интересный и малоизвестный факт из любой области знания. "
    "Факт должен быть точным и удивительным. "
    "Не длиннее 4 предложений. "
    'Начни сразу с факта, без вступлений вроде "Вот факт".'
)


async def send_random_fact(message: Message) -> None:
    await message.bot.send_chat_action(
        chat_id=message.chat.id,
        action=ChatAction.TYPING,
    )
    fact = await ask_gpt(user_message=FACT_PROMPT)
    safe_fact = escape(fact)

    try:
        photo = FSInputFile("images/random.png")
        await message.answer_photo(
            photo=photo,
            caption=f"Случайный факт\n\n{safe_fact}",
            reply_markup=random_keyboard(),
        )
    except Exception as exc:
        logger.error("Не удалось отправить фото: %s", exc)
        await message.answer(
            f"Случайный факт\n\n{safe_fact}",
            reply_markup=random_keyboard(),
        )


@router.message(Command("random"))
async def cmd_random(message: Message) -> None:
    await send_random_fact(message)


@router.callback_query(F.data == "random:again")
async def cmd_random_again(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.delete()
    await send_random_fact(callback.message)


@router.callback_query(F.data == "random:stop")
async def cmd_random_stop(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.delete()
    await callback.message.answer(
        "Выбери нужный пункт:",
        reply_markup=main_menu(),
    )
