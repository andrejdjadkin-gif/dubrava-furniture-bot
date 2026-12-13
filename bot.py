import asyncio
import logging
import os
from html import escape
from urllib.parse import quote

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "").strip()
MANAGER_USERNAME = os.getenv("MANAGER_USERNAME", "manager_username").strip().lstrip("@")
TELEGRAM_CHANNEL = os.getenv("TELEGRAM_CHANNEL", "https://t.me/").strip()
MAP_URL = os.getenv("MAP_URL", "https://yandex.ru/maps/").strip()

if not TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN. Скопируйте .env.example в .env и укажите токен от @BotFather.")

dp = Dispatcher()

# Иллюстративные фотографии интерьеров. Замените на реальные фотографии мастерской перед запуском рекламы.
PHOTOS = {
    "kitchen": [
        "https://images.unsplash.com/photo-1600217762474-3c6b5b4b2b1d?w=1200",
        "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=1200",
        "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=1200",
    ],
    "wardrobe": [
        "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=1200",
        "https://images.unsplash.com/photo-1616486029423-aaa4789e8c9a?w=1200",
        "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?w=1200",
    ],
    "kids": [
        "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?w=1200",
        "https://images.unsplash.com/photo-1616486029423-aaa4789e8c9a?w=1200",
        "https://images.unsplash.com/photo-1600217762474-3c6b5b4b2b1d?w=1200",
    ],
    "works": [
        "https://images.unsplash.com/photo-1600217762474-3c6b5b4b2b1d?w=1200",
        "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=1200",
        "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=1200",
        "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=1200",
        "https://images.unsplash.com/photo-1616486029423-aaa4789e8c9a?w=1200",
        "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?w=1200",
        "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?w=1200",
        "https://images.unsplash.com/photo-1600607687670-9fa3c6c5a5a5?w=1200",
    ],
}

def btn(text: str, data: str):
    return InlineKeyboardButton(text=text, callback_data=data)

def menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("ℹ️ О нас", "about"), btn("🪑 Что мы делаем", "catalog")],
        [btn("📸 Наши работы", "works"), btn("🛠 Как мы работаем", "process")],
        [btn("⭐ Отзывы", "reviews"), btn("📍 Контакты", "contacts")],
        [btn("📐 Вызвать замерщика", "measure")],
    ])

def back_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[btn("⬅️ Назад в меню", "home")]])

def catalog_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("Кухни", "kitchen")],
        [btn("Шкафы и гардеробные", "wardrobe")],
        [btn("Детская мебель", "kids")],
        [btn("⬅️ Назад в меню", "home")],
    ])

def manager_url():
    return f"https://t.me/{quote(MANAGER_USERNAME)}" if MANAGER_USERNAME and MANAGER_USERNAME != "manager_username" else "https://t.me/"

async def show_home(target, *, edit=False):
    text = (
        "Здравствуйте! Это мебельная мастерская «Дубрава».\n\n"
        "Делаем кухни, шкафы и детскую мебель на заказ — по вашим размерам, "
        "из качественных материалов, с гарантией 2 года.\n\n"
        "Выберите, что вас интересует 👇"
    )
    if edit:
        await target.message.edit_text(text, reply_markup=menu_kb())
    else:
        await target.answer(text, reply_markup=menu_kb())

async def send_section_photo(message: Message, photo: str, caption: str):
    try:
        await message.answer_photo(photo=photo, caption=caption)
    except Exception as exc:
        logging.warning("Не удалось загрузить фото %s: %s", photo, exc)

@dp.message(CommandStart())
async def start(message: Message):
    await show_home(message)

@dp.message(Command("menu"))
async def menu_command(message: Message):
    await show_home(message)

@dp.callback_query(F.data == "home")
async def home(callback: CallbackQuery):
    await callback.answer()
    await show_home(callback, edit=True)

@dp.callback_query(F.data == "about")
async def about(callback: CallbackQuery):
    await callback.answer()
    text = (
        "🏡 <b>О мастерской «Дубрава»</b>\n\n"
        "Изготавливаем мебель на заказ в Екатеринбурге с 2015 года. "
        "У нас собственное производство и команда из 12 человек.\n\n"
        "• 9 лет на рынке\n• Более 1 200 проектов\n"
        "• Бесплатный замер и 3D-проект\n• Гарантия 2 года\n\n"
        "Помогаем продумать удобную мебель под ваш интерьер и бюджет."
    )
    await callback.message.edit_text(text, reply_markup=back_kb())

@dp.callback_query(F.data == "catalog")
async def catalog(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text("🪑 <b>Что мы делаем</b>\n\nВыберите направление:", reply_markup=catalog_kb())

PRODUCTS = {
    "kitchen": ("🍽 <b>Кухни на заказ</b>", "Проектируем и изготавливаем кухни под размеры помещения. Подберём материалы, фурнитуру и наполнение.", "от 45 000 ₽ за погонный метр", "30–40 дней"),
    "wardrobe": ("🚪 <b>Шкафы и гардеробные</b>", "Шкафы-купе и гардеробные с продуманным хранением — для квартир, домов и новостроек.", "от 35 000 ₽", "20–25 дней"),
    "kids": ("🧸 <b>Детская мебель</b>", "Создаём удобные и функциональные комплекты для детской комнаты с учётом возраста и пространства.", "от 60 000 ₽ за комплект", "25–30 дней"),
}

@dp.callback_query(F.data.in_(PRODUCTS.keys()))
async def product(callback: CallbackQuery):
    await callback.answer()
    key = callback.data
    title, description, price, term = PRODUCTS[key]
    await callback.message.edit_text(
        f"{title}\n\n{description}\n\n💰 <b>Цена:</b> {price}\n⏱ <b>Срок:</b> {term}\n\n"
        "Точная стоимость зависит от размеров, материалов и комплектации.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("📐 Вызвать замерщика", "measure")],
            [btn("⬅️ К направлениям", "catalog")],
            [btn("⬅️ Назад в меню", "home")],
        ])
    )
    for photo in PHOTOS[key][:3]:
        await send_section_photo(callback.message, photo, "Пример интерьера. Фотографии демонстрационные.")

@dp.callback_query(F.data == "works")
async def works(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "📸 <b>Наши работы</b>\n\nНиже — примеры мебели и интерьерных решений. "
        "Фотографии сейчас демонстрационные; замените их на реальные проекты мастерской.\n\n"
        f"Больше новостей и проектов: {escape(TELEGRAM_CHANNEL)}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Открыть Telegram-канал", url=TELEGRAM_CHANNEL)],
            [btn("⬅️ Назад в меню", "home")],
        ])
    )
    for index, photo in enumerate(PHOTOS["works"], start=1):
        await send_section_photo(callback.message, photo, f"Пример работы {index}/8")

@dp.callback_query(F.data == "process")
async def process(callback: CallbackQuery):
    await callback.answer()
    text = (
        "🛠 <b>Как мы работаем</b>\n\n"
        "1️⃣ <b>Замер и консультация</b> — бесплатно обсуждаем задачу и снимаем размеры.\n\n"
        "2️⃣ <b>3D-проект и смета</b> — подготовим за 2 дня.\n\n"
        "3️⃣ <b>Договор</b> — согласуем детали и вносим предоплату 50%.\n\n"
        "4️⃣ <b>Производство</b> — изготовим мебель по утверждённому проекту.\n\n"
        "5️⃣ <b>Доставка и сборка</b> — привезём, установим, вы оплачиваете остаток."
    )
    await callback.message.edit_text(text, reply_markup=back_kb())

@dp.callback_query(F.data == "reviews")
async def reviews(callback: CallbackQuery):
    await callback.answer()
    text = (
        "⭐ <b>Отзывы клиентов</b>\n\n"
        "«Кухню сделали точно в срок, всё до миллиметра. Спасибо Андрею и бригаде!»\n— Наталья\n\n"
        "«Заказывали гардеробную в новостройку. Помогли с проектом, влезло всё и даже больше»\n— Игорь\n\n"
        "«Детская получилась как в журнале, дочь в восторге»\n— Елена"
    )
    await callback.message.edit_text(text, reply_markup=back_kb())

@dp.callback_query(F.data == "contacts")
async def contacts(callback: CallbackQuery):
    await callback.answer()
    text = (
        "📍 <b>Контакты</b>\n\n"
        "📞 Телефон: <a href=\"tel:+73430001234\">+7 (343) 000-12-34</a>\n"
        f"💬 Менеджер в Telegram: {escape(manager_url())}\n\n"
        "🏠 Шоурум: Екатеринбург, ул. Мастеров, 12\n"
        "🕙 Пн–сб: 10:00–19:00\nВоскресенье — выходной"
    )
    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Открыть чат с менеджером", url=manager_url())],
        [InlineKeyboardButton(text="📍 Открыть карту", url=MAP_URL)],
        [btn("⬅️ Назад в меню", "home")],
    ]))

@dp.callback_query(F.data == "measure")
async def measure(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "📐 <b>Вызвать замерщика</b>\n\n"
        "Напишите менеджеру — он ответит на вопросы и согласует удобное время бесплатного замера.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Написать менеджеру", url=manager_url())],
            [btn("⬅️ Назад в меню", "home")],
        ])
    )

async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
