import logging

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from data.topics import TOPICS
from keyboards.inline import after_answer_keyboard, topics_keyboard
from states.state import QuizStates
from utils.quiz_generate import check_answer, send_next_question

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("quiz"))
async def cmd_quiz(message: Message, state: FSMContext) -> None:
    await state.set_state(QuizStates.choosing_topic)

    caption = "Квиз с ChatGPT\nВыбери тему — и погнали!"
    try:
        photo = FSInputFile("images/quiz.png")
        await message.answer_photo(
            photo=photo,
            caption=caption,
            reply_markup=topics_keyboard(TOPICS),
        )
    except Exception:
        await message.answer(caption, reply_markup=topics_keyboard(TOPICS))


@router.callback_query(QuizStates.choosing_topic, F.data.startswith("quiz:topic:"))
async def on_topic_chosen(callback: CallbackQuery, state: FSMContext) -> None:
    topic_key = callback.data.split(":")[-1]
    if topic_key not in TOPICS:
        await callback.answer("Неизвестная тема")
        return

    topic = TOPICS[topic_key]
    await state.update_data(
        topic_key=topic_key,
        topic=topic,
        score=0,
        total=0,
        current_question="",
    )
    await state.set_state(QuizStates.answering)
    await callback.answer(f"Тема: {topic['name'].strip()}")

    text = f"{topic['name'].strip()} — отличный выбор! Генерирую вопрос..."
    try:
        await callback.message.edit_caption(caption=text)
    except Exception:
        await callback.message.edit_text(text)

    await send_next_question(callback.message, state, topic_key)


@router.message(QuizStates.answering, F.text)
async def cmd_answer(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    current_question = data.get("current_question", "")
    score = data.get("score", 0)
    total = data.get("total", 0)

    if not current_question:
        await message.answer("Что-то пошло не так. Начни заново: /quiz")
        await state.clear()
        return

    await message.bot.send_chat_action(
        chat_id=message.chat.id,
        action=ChatAction.TYPING,
    )

    is_correct, explanation = await check_answer(current_question, message.text)
    new_total = total + 1
    new_score = score + 1 if is_correct else score

    await state.update_data(
        score=new_score,
        total=new_total,
        current_question="",
    )

    result_header = "✅ Верно" if is_correct else "⛔️ Неверно"
    await message.answer(
        f"{result_header}\n\n"
        f"{explanation}\n\n"
        f"Счет: {new_score}/{new_total}",
        reply_markup=after_answer_keyboard(),
    )


@router.callback_query(F.data == "quiz:next")
async def on_quiz_next(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)
    data = await state.get_data()
    topic_key = data.get("topic_key")
    if not topic_key:
        await state.clear()
        await callback.message.answer("Квиз сброшен. Начни заново: /quiz")
        return
    await send_next_question(callback.message, state=state, topic_key=topic_key)


@router.callback_query(F.data == "quiz:change_topic")
async def on_quiz_change_topic(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(QuizStates.choosing_topic)
    await state.update_data(score=0, total=0, current_question="", topic_key=None)
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        "Выбери новую тему:",
        reply_markup=topics_keyboard(TOPICS),
    )


@router.callback_query(F.data == "quiz:stop")
async def on_quiz_stop(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    score = data.get("score", 0)
    total = data.get("total", 0)
    await state.clear()
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)

    if total == 0:
        verdict = "Ты не ответил ни на один вопрос."
    elif score == total:
        verdict = "Идеальный результат!"
    elif score / total >= 0.75:
        verdict = "Отличный результат!"
    elif score / total >= 0.4:
        verdict = "Неплохо, есть куда расти!"
    else:
        verdict = "Стоит подтянуть знания."

    await callback.message.answer(
        "Квиз завершен!\n\n"
        f"Итого: {score} из {total}\n\n"
        f"{verdict}"
    )


@router.callback_query(F.data == "quiz:cancel")
async def on_quiz_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    try:
        await callback.message.edit_caption(caption="Квиз отменен")
    except Exception:
        await callback.message.edit_text("Квиз отменен")
