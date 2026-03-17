from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


TRANSLATE_LANGUAGES = {
    "en": "🇬🇧 Английский",
    "ru": "🇷🇺 Русский",
    "et": "🇪🇪 Эстонский",
    "pl": "🇵🇱 Польский",
    "de": "🇩🇪 Немецкий",
}

RECOMMEND_CATEGORIES = {
    "movies": "🎬 Фильмы",
    "books": "📚 Книги",
    "music": "🎵 Музыка",
}


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎲 Случайный факт", callback_data="menu:random")],
            [InlineKeyboardButton(text="🤖 ChatGPT", callback_data="menu:gpt")],
            [InlineKeyboardButton(text="🎭 Диалог с личностью", callback_data="menu:talk")],
            [InlineKeyboardButton(text="🧠 Квиз", callback_data="menu:quiz")],
            [InlineKeyboardButton(text="🌐 Переводчик", callback_data="menu:translate")],
            [InlineKeyboardButton(text="🎞 Рекомендации", callback_data="menu:recommend")],
        ]
    )


def random_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔁 Хочу еще факт", callback_data="random:again")],
            [InlineKeyboardButton(text="⛔️ Закончить", callback_data="random:stop")],
        ]
    )


def gpt_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⛔️ Закончить", callback_data="gpt:stop")]]
    )


def persons_keyboard(persons: dict) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=f"{data['emoji']} {data['name']}",
                callback_data=f"talk:person:{key}",
            )
        ]
        for key, data in persons.items()
    ]
    buttons.append([InlineKeyboardButton(text="⛔️ Отмена", callback_data="talk:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)



def talk_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Сменить собеседника", callback_data="talk:change")],
            [InlineKeyboardButton(text="⛔️ Закончить", callback_data="talk:stop")],
        ]
    )



def topics_keyboard(topics: dict) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=data["name"].strip(), callback_data=f"quiz:topic:{key}")]
        for key, data in topics.items()
    ]
    buttons.append([InlineKeyboardButton(text="⛔️ Отмена", callback_data="quiz:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)



def after_answer_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="▶️ Следующий вопрос", callback_data="quiz:next")],
            [InlineKeyboardButton(text="🔄 Сменить тему", callback_data="quiz:change_topic")],
            [InlineKeyboardButton(text="⛔️ Закончить квиз", callback_data="quiz:stop")],
        ]
    )



def translate_languages_keyboard() -> InlineKeyboardMarkup:
    rows = []
    for key, name in TRANSLATE_LANGUAGES.items():
        rows.append([
            InlineKeyboardButton(text=name, callback_data=f"translate:lang:{key}")
        ])
    rows.append([InlineKeyboardButton(text="⛔️ Закончить", callback_data="translate:stop")])
    return InlineKeyboardMarkup(inline_keyboard=rows)



def translate_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🌐 Сменить язык", callback_data="translate:change")],
            [InlineKeyboardButton(text="⛔️ Закончить", callback_data="translate:stop")],
        ]
    )



def recommendation_categories_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=name, callback_data=f"recommend:category:{key}")]
        for key, name in RECOMMEND_CATEGORIES.items()
    ]
    rows.append([InlineKeyboardButton(text="⛔️ Закончить", callback_data="recommend:stop")])
    return InlineKeyboardMarkup(inline_keyboard=rows)



def recommendation_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👎 Не нравится", callback_data="recommend:dislike")],
            [InlineKeyboardButton(text="⛔️ Закончить", callback_data="recommend:stop")],
        ]
    )
