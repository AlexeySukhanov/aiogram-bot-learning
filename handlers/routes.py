from pathlib import Path

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from forms.user import Form
from aiogram.fsm.context import FSMContext
from aiogram import Bot
from aiogram.types import BufferedInputFile
import aiosqlite
import asyncio


router = Router()

subscribers = set()

async def notifier(bot: Bot):
    while True:
        if subscribers:
            for user_id in list(subscribers):
                try:
                    await bot.send_message(user_id, "Ваше стандартное сообщение")
                except Exception:
                    pass    

        await asyncio.sleep(10)                    



@router.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Привет\n"
        "Я могу помочь с рассылкой!\n\n"
        "Команды:\n"
        "/subscribe - Подписаться на уведомления\n"
        "/unsubscribe - отписка\n"
        "/subscribers - список подписчиков"
    )

@router.message(Command("subscribe"))
async def subscribe(message: Message):
    user_id = message.from_user.id
    subscribers.add(user_id)    
    await message.answer("Вы подписанны")

@router.message(Command("unsubscribe"))
async def unsubscribe(message: Message):
    user_id = message.from_user.id
    subscribers.discard(user_id)
    await message.answer("Вы отписались от подписки")


@router.message(Command("subscribers"))
async def subscribers_cmd(message: Message):
    if not subscribers:
        await message.answer("Пока никого нет.")
        return
    text = "Подписчики:\n"
    for user_id in subscribers:
        text += f"{user_id}\n"
    await message.answer(text)    


####################################################

# # ---- START: sqlite work functions
# DB_NAME = "tgbotlearning.sql"

# # Функция инициализации базы данных
# async def init_db():
#     async with aiosqlite.connect(DB_NAME) as db:
#         await db.execute("""
#             CREATE TABLE IF NOT EXISTS users (
#                 id INTEGER PRIMARY KEY,
#                 full_name TEXT,
#                 age INTEGER
#                 )
#                 """)
#         await db.commit()

# # Функция добавления пользователя
# async def add_user(full_name: str, age: int):
#     async with aiosqlite.connect(DB_NAME) as db:
#         await db.execute("INSERT INTO users (full_name, age) VALUES (?, ?)", (full_name, age))
#         await db.commit()

# # Функция для получения всех пользователей
# async def get_users():
#     async with aiosqlite.connect(DB_NAME) as db:
#         cursor = await db.execute("SELECT full_name, age FROM users")
#         result = await cursor.fetchall()
#         return result


# # ---- END: sqlite work functions

# @router.message(Command("start"))
# async def start(message: Message):
#     await init_db()
#     await message.answer("Привет!\nПропишите команду /reg AGE.")

# @router.message(Command("reg"))
# async def reg(message: Message):
#     parts = message.text.strip().split()

#     if len(parts) != 2 or not parts[1].isdigit():
#         await message.answer("Неверный формат команды /reg AGE")
#         return

#     await add_user(message.from_user.full_name, int(parts[1]))
#     await message.answer(f"Пользователь {message.from_user.full_name} зарегистрирован с возрастом {parts[1]} лет")

# @router.message(Command("users"))
# async def show_users(message: Message):
#     users = await get_users()
#     if not users:
#         await message.answer("Пользователей не найдено")
#         return

#     text = "Пользователи в базе:\n\n"
#     for full_name, age in users:
#         text += f"{full_name} - {age}\n"
#     await message.answer(text)

####################################################




####################################################

# # ---- START: API work functions
# import aiohttp
#
# HTTP_HEADERS = {
#     "User-Agent": (
#         "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
#         "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
#     ),
# }
#
# async def get_product(session: aiohttp.ClientSession, product_id: int):
#     url = f"https://fakestoreapi.com/products/{product_id}"
#     async with session.get(url) as response:
#         if response.status != 200:
#             return None
#         return await response.json()
#
# async def download_image(session: aiohttp.ClientSession, url: str) -> bytes | None:
#     async with session.get(url, headers=HTTP_HEADERS) as response:
#         if response.status != 200:
#             return None
#         content_type = response.headers.get("Content-Type", "")
#         if not content_type.startswith("image/"):
#             return None
#         return await response.read()
#
# # ---- END: API work functions


# Обработка команды /start
# @router.message(Command("start"))
# async def start(message: Message):
#     await message.answer(
#         "Привет! Я простой бот-магазин.\nВведите команду /product ID\n\nПример:<code>/product 123</code>",
#         parse_mode="HTML"
#     )
#
# # Обработка команды /product
# @router.message(Command("product"))
# async def get_product_cmd(message: Message):
#     parts = message.text.strip().split()
#
#     # /product 123 — ровно команда и один числовой ID
#     if len(parts) != 2 or not parts[1].isdigit():
#         await message.answer("Некорректный формат команды. Пример: /product 123")
#         return
#
#     product_id = parts[1]
#
#     await message.answer(f"Ищу товар с ID: {product_id}...")
#
#     try:
#         async with aiohttp.ClientSession() as session:
#             product = await get_product(session, int(product_id))
#             if product is None:
#                 await message.answer("Продукт не найден")
#                 return
#
#             title = product.get("title", "Без названия")
#             price = product.get("price", "Цена не указана")
#             description = product.get("description", "Описание отсутствует")
#             category = product.get("category", "Категория не указана")
#             image_url = product.get("image")
#
#             text = (
#                 f"<b>{title}</b>\n"
#                 f"Цена: <i>{price}</i>\n"
#                 f"Категория: <i>{category}</i>\n"
#                 f"{description}"
#             )
#
#             image_data = await download_image(session, image_url) if image_url else None
#     except Exception as e:
#         await message.answer(f"Ошибка при поиске товара: {e}\n")
#         return
#
#     if image_data:
#         photo = BufferedInputFile(image_data, filename="product.jpg")
#         await message.answer_photo(photo, caption=text, parse_mode="HTML")
#     else:
#         await message.answer(text, parse_mode="HTML")
####################################################



####################################################
# # Обработка команды /start
# @router.message(Command("start"))
# async def start(message: Message, state: FSMContext):
#     await message.answer("Давайте начнём заполнять анкету!\nВведите ваше имя:")
#     await state.set_state(Form.name)
#
# # Обработка отмены, /cancel
# @router.message(Command("cancel"))
# async def cancel(message: Message, state: FSMContext):
#     await message.answer("Операция отменена. Анкета не сохранена.")
#     await state.clear()
#
# # Обработка имени
# @router.message(Form.name, F.text)
# async def process_name(message: Message, state: FSMContext):
#     await state.update_data(name=message.text)
#     await message.answer("Отлично!\n А теперь введите ваш возраст:")
#     await state.set_state(Form.age)
#
# # Обработка возраста
# @router.message(Form.age, F.text)
# async def process_age(message: Message, state: FSMContext):
#     if not message.text.isdigit():
#         await message.answer("Пожалуйста, введите возраст в виде числа.")
#         return
#
#     if  int(message.text) < 1 or int(message.text) > 120:
#         await message.answer("Пожалуйста, введите корректный возраст.")
#         return
#
#     await state.update_data(age=int(message.text))
#     await message.answer("Отлично!\n А теперь введите ваш email:")
#     await state.set_state(Form.email)
#
# # Обработка email
# @router.message(Form.email, F.text)
# async def process_name(message: Message, state: FSMContext):
#     email_text = message.text
#     if "@" not in email_text or "." not in email_text:
#         await message.answer("Пожалуйста, введите корректный email.")
#         return
#
#     await state.update_data(email=email_text)
#
#     data = await state.get_data()
#     name = data['name']
#     age = data['age']
#     email = data['email']
#
#     await message.answer(f"Данные получены, спасибо\nИмя: {name}\nВозраст: {age}\nEmail: {email}")
#     await state.clear()
#
# # Обработка фото
# @router.message(F.photo)
# async def process_photo(message: Message):
#     photo = message.photo[-1]
#     file_id = photo.file_id
#
#     await message.answer(
#         f"Фото сохранено с ID: <code>{file_id}</code>",
#         parse_mode="HTML"
#     )
#
#     await message.answer_photo(file_id, caption="Вот ваше фото")
#
#
# # Обработка видео
# @router.message(F.video)
# async def process_video(message: Message):
#     video = message.video
#     file_id = video.file_id
#     duration = video.duration
#
#     await message.answer(
#         f"Видео сохранено с ID: <code>{file_id}</code>\nДлительность: {duration} секунд",
#         parse_mode="HTML"
#     )
#     await message.answer_video(file_id, caption="Вот ваше видео")
#
# # Обработка анимаций
# @router.message(F.animation)
# async def process_animation(message: Message):
#     animation = message.animation
#     file_id = animation.file_id
#     await message.answer(
#         f"Анимация сохранена с ID: <code>{file_id}</code>",
#         parse_mode="HTML"
#     )
#     await message.answer_animation(file_id, caption="Вот ваша анимация")
#
# # Обработка документов
# @router.message(F.document)
# async def process_document(message: Message, bot: Bot):
#     document = message.document
#     file_id = document.file_id
#
#     file = await bot.get_file(file_id)
#     file_path = file.file_path
#     local_path = f'downloads/{file_path}'
#
#     await bot.download_file(file_path, local_path)
#     await message.answer(f"Файл сохранён: {local_path}")
#
# # Обработчик команды /download
# @router.message(Command("download"))
# async def send_file(message: Message):
#     file = FSInputFile(Path("files/example.txt"))
#     await message.answer_document(file, caption="Вот ваш файл")











###################################################
# def get_main_reply_keyboardget_main_reply_keyboard():
#     keyboard = ReplyKeyboardMarkup(
#         keyboard = [
#           [KeyboardButton(text="О боте")],
#           [KeyboardButton(text="Старт"), KeyboardButton(text="Помощь")]
#         ],
#         resize_keyboard=True
#     )
#     return keyboard
#
# def get_main_inline_keyboard():
#     keyboard = InlineKeyboardMarkup(
#         inline_keyboard = [
#             [InlineKeyboardButton(text="Открыть сайт", url="https://example.com")],
#             [InlineKeyboardButton(text="Подробнее", callback_data="info_more")]
#         ]
#     )
#     return keyboard
#
# @router.callback_query(lambda query: query.data == "info_more")
# async def proccess_info_more(callback: CallbackQuery):
#     await callback.message.answer("Это дополнительная информация о боте. Здесь можно разместить более подробное описание или ссылки на документацию.")
#     await callback.answer()
#
# @router.message(Command("start"))
# @router.message(F.text.lower() == "старт")
# async def start(message: Message):
#     await message.answer(f"Привет {message.from_user.full_name}!\nНапиши /help, <b>чтобы</b> <i>узнать</i>, что я умею.\n<a href='https://example.com'>Пример ссылки</a>", parse_mode="HTML")
#
# @router.message(Command("help"))
# async def help(message: Message):
#     await message.answer("Команды бота:\n/start - приветствие\n/help - список команд\n/about - информация о боте", reply_markup=get_main_reply_keyboard())
#
# @router.message(Command("about"))
# async def about(message: Message):
#     await message.answer("Я - *простой бот* для тестирования _функционала_ aiogram. Я создан для демонстрации возможностей библиотеки aiogram.", parse_mode="Markdown", reply_markup=get_main_inline_keyboard())
#
# @router.message()
# async def echo(message: Message):
#     await message.answer(f"Ты написал: {message.text}")
