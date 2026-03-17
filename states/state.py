from aiogram.fsm.state import State, StatesGroup


class GptStates(StatesGroup):
    chatting = State()


class TalkStates(StatesGroup):
    choosing_person = State()
    chatting = State()


class QuizStates(StatesGroup):
    choosing_topic = State()
    answering = State()


class TranslateStates(StatesGroup):
    choosing_language = State()
    translating = State()


class RecommendationStates(StatesGroup):
    choosing_category = State()
    waiting_for_genre = State()
    showing_recommendation = State()
