from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def get_main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Почати тренування")],
            [KeyboardButton(text="Сьогоднішній план"), KeyboardButton(text="Прогрес")],
            [KeyboardButton(text="Стрік"), KeyboardButton(text="Моя вага")],
            [KeyboardButton(text="Налаштування")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Обери дію...",
    )