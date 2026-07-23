# ==================== bot.py ====================
import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from config import BOT_TOKEN, ADMIN_IDS
from handlers import start, search, profile, pricing, activation, admin
from database import db

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Регистрация роутеров
dp.include_router(start.router)
dp.include_router(search.router)
dp.include_router(profile.router)
dp.include_router(pricing.router)
dp.include_router(activation.router)
dp.include_router(admin.router)

async def main():
    print("🐟 FISH OSINT Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())


# ==================== config.py ====================
import os

BOT_TOKEN = "8533413107:AAGL_5ctFedHJ8M_rzLt7Euvx7epBEOShpk"

# ID администраторов
ADMIN_IDS = [8557521484, 7757856152]

# Путь к баннеру
BANNER_PATH = "/storage/emulated/0/Download/AyuGram/Telegram/IMG_20260723_080327_334.jpg"

# ==================== API КОНФИГУРАЦИЯ ====================

# BIGBASE
BIGBASE_API_KEY = "n1rBgz1z2LPXHYmVvXIRR4ccIKhrsqFi"
BIGBASE_URL = "https://bigbase.top/api"

# AnyScan
ANYSCAN_API_KEY = "8d99e46b-30d1-4018-9dc3-09029506cc06"
ANYSCAN_URL = "http://anyscan.duckdns.org"

# JITLER (несколько ключей)
JITLER_KEYS = [
    "JPl3E4Ng68hyIyWnojUL8XxF",
    "OOm8kHwpAAzqOnxqCVGMnUze",
    "kUULzKkHsZCqsKZyHEGi2z2M"
]
JITLER_URL = "https://api.jitler.top"

# EASY API
EASY_API_KEY = "router:2zANwjuE"
EASY_URL = "https://easyapi-production-cb27.up.railway.app"

# NIGHTSEARCH
NIGHTSEARCH_API_KEY = "sk_66beac29ce86f915b184a9ddde7aecbfc6177ab265cf5c1f579ce53219422234"
NIGHTSEARCH_URL = "https://NightSearch.life"

# CERERA (несколько ключей)
CERERA_KEYS = [
    "ca_wTnz0TTrVen-BhayloKHAjO1T-JVCdVlG9Lid_3DQOo",
    "ca_txMjvTMyAwKAQVHZZHWQ4gOBJok_7iMy9MWDlteCJTA"
]
CERERA_URL = "https://cerera.cc"

# ==================== ОЧЕРЕДЬ API ДЛЯ ПРЕМИУМ ПОИСКА ====================

PREMIUM_API_QUEUE = [
    {
        "name": "AnyScan",
        "url": ANYSCAN_URL,
        "key": ANYSCAN_API_KEY,
        "priority": 1
    },
    {
        "name": "BIGBASE",
        "url": BIGBASE_URL,
        "key": BIGBASE_API_KEY,
        "priority": 2
    },
    {
        "name": "JITLER",
        "url": JITLER_URL,
        "key": JITLER_KEYS[0],
        "priority": 3
    },
    {
        "name": "EASY API",
        "url": EASY_URL,
        "key": EASY_API_KEY,
        "priority": 4
    },
    {
        "name": "NIGHTSEARCH",
        "url": NIGHTSEARCH_URL,
        "key": NIGHTSEARCH_API_KEY,
        "priority": 5
    },
    {
        "name": "CERERA",
        "url": CERERA_URL,
        "key": CERERA_KEYS[0],
        "priority": 6
    }
]

# Стоимость подписок (в запросах)
PRICES = {
    "standard": 100,
    "premium": 500,
    "vip": 1500
}

# Способы оплаты
PAYMENT_METHODS = [
    "💳 Карта (Сбер/Тинькофф)",
    "🪙 Криптовалюта (USDT/BTC)",
    "📱 СБП"
]

# База данных
DATABASE_PATH = "fish_osint.db"


# ==================== database.py ====================
import sqlite3
from datetime import datetime
import json

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    subscription TEXT DEFAULT 'standard',
                    balance INTEGER DEFAULT 10,
                    referrer_id INTEGER,
                    is_admin INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS promo_codes (
                    code TEXT PRIMARY KEY,
                    reward_type TEXT,
                    reward_value TEXT,
                    expires_at TIMESTAMP,
                    created_by INTEGER,
                    used_by INTEGER,
                    used_at TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS search_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    search_type TEXT,
                    query TEXT,
                    result TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def get_user(self, user_id):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            return cursor.fetchone()

    def create_user(self, user_id, username, first_name, referrer_id=None):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (user_id, username, first_name, referrer_id)
                VALUES (?, ?, ?, ?)
            """, (user_id, username, first_name, referrer_id))
            conn.commit()

    def update_balance(self, user_id, amount):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
            conn.commit()

    def update_subscription(self, user_id, sub_type):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET subscription = ? WHERE user_id = ?", (sub_type, user_id))
            conn.commit()

    def set_admin(self, user_id, is_admin):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET is_admin = ? WHERE user_id = ?", (is_admin, user_id))
            conn.commit()

    def get_all_users(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id, username, first_name, subscription, balance FROM users")
            return cursor.fetchall()

    def get_search_stats(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM search_history")
            total = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(DISTINCT user_id) FROM search_history")
            users = cursor.fetchone()[0]
            return total, users

    def save_search_history(self, user_id: int, search_type: str, query: str, result: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO search_history (user_id, search_type, query, result)
                VALUES (?, ?, ?, ?)
            """, (user_id, search_type, query, result))
            conn.commit()

    def get_user_history(self, user_id: int, limit: int = 10):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT search_type, query, created_at
                FROM search_history
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (user_id, limit))
            return cursor.fetchall()

db = Database(DATABASE_PATH)


# ==================== handlers/start.py ====================
from aiogram import Router, types, F
from aiogram.types import Message, CallbackQuery
from database import db
from config import BANNER_PATH

router = Router()

@router.message(F.text == "/start")
async def start_command(message: Message):
    user_id = message.from_user.id
    referrer_id = None
    
    if message.text.startswith("/start "):
        try:
            referrer_id = int(message.text.split()[1])
        except:
            pass
    
    user = db.get_user(user_id)
    if not user:
        db.create_user(user_id, message.from_user.username, message.from_user.first_name, referrer_id)
    
    try:
        with open(BANNER_PATH, "rb") as photo:
            await message.answer_photo(photo, caption="🐟 Добро пожаловать в FISH OSINT!")
    except:
        await message.answer("🐟 Добро пожаловать в FISH OSINT!")
    
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔍 Поиск", callback_data="menu_search")],
        [types.InlineKeyboardButton(text="👤 Профиль", callback_data="menu_profile")],
        [types.InlineKeyboardButton(text="💰 Прайс", callback_data="menu_pricing")],
        [types.InlineKeyboardButton(text="🎟️ Активация", callback_data="menu_activation")]
    ])
    
    await message.answer(
        "📌 **Главное меню FISH OSINT**\n\nВыберите действие:",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery):
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔍 Поиск", callback_data="menu_search")],
        [types.InlineKeyboardButton(text="👤 Профиль", callback_data="menu_profile")],
        [types.InlineKeyboardButton(text="💰 Прайс", callback_data="menu_pricing")],
        [types.InlineKeyboardButton(text="🎟️ Активация", callback_data="menu_activation")]
    ])
    await callback.message.edit_text(
        "📌 **Главное меню FISH OSINT**\n\nВыберите действие:",
        reply_markup=keyboard
    )


# ==================== handlers/search.py ====================
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from database import db
from utils.api_client import search_api
from utils.report_generator import generate_html_report
from utils.premium_search_engine import premium_engine
import asyncio
import json

router = Router()

class SearchStates(StatesGroup):
    waiting_query = State()
    waiting_premium_query = State()

@router.callback_query(F.data == "menu_search")
async def menu_search(callback: CallbackQuery):
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="📋 Стандартный поиск", callback_data="search_standard")],
        [types.InlineKeyboardButton(text="💎 Премиум поиск", callback_data="search_premium")],
        [types.InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
    ])
    await callback.message.edit_text(
        "🔍 **Выберите тип поиска:**\n\n"
        "📋 Стандартный - BIGBASE (1 запрос)\n"
        "💎 Премиум - Все API (Premium/VIP подписка)",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(F.data == "search_standard")
async def standard_search_start(callback: CallbackQuery, state: FSMContext):
    user = db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Сначала зарегистрируйтесь через /start", show_alert=True)
        return
    
    if user[4] <= 0:
        await callback.answer("❌ Недостаточно запросов! Пополните баланс.", show_alert=True)
        return
    
    await callback.message.edit_text(
        "🔍 **Стандартный поиск (BIGBASE)**\n\n"
        "Введите данные для поиска:\n"
        "• ФИО\n"
        "• Номер телефона\n"
        "• Адрес\n"
        "• Email\n\n"
        "⚠️ 1 запрос будет списан с баланса"
    )
    await state.set_state(SearchStates.waiting_query)
    await callback.answer()

@router.message(SearchStates.waiting_query)
async def process_standard_search(message: Message, state: FSMContext):
    query = message.text.strip()
    user_id = message.from_user.id
    user = db.get_user(user_id)
    
    if not query:
        await message.answer("❌ Введите корректные данные")
        return
    
    db.update_balance(user_id, -1)
    
    status_msg = await message.answer("⏳ Поиск через BIGBASE...")
    
    try:
        result = await search_api(query, api_type="standard")
        
        if not result:
            db.update_balance(user_id, 1)
            await status_msg.edit_text("❌ Данные не найдены или API недоступен")
            return
        
        html_report = generate_html_report(result)
        
        result_text = (
            f"✅ **Результаты поиска (BIGBASE):**\n\n"
            f"👤 **Имя:** {result.get('name', 'Не найдено')}\n"
            f"📱 **Телефон:** {result.get('phone', 'Не найдено')}\n"
            f"📍 **Адрес:** {result.get('address', 'Не найдено')}\n"
            f"📧 **Email:** {result.get('email', 'Не найдено')}\n"
            f"🌐 **Соц. сети:** {result.get('social', 'Не найдено')}\n"
            f"💼 **Работа:** {result.get('work', 'Не найдено')}"
        )
        
        await status_msg.edit_text(result_text)
        
        await message.answer_document(
            document=types.BufferedInputFile(
                html_report.encode('utf-8'),
                filename=f"report_{user_id}_{int(asyncio.get_event_loop().time())}.html"
            ),
            caption="📄 **Полный отчёт FISH OSINT**"
        )
        
        db.save_search_history(user_id, "standard", query, json.dumps(result, ensure_ascii=False))
        
    except Exception as e:
        db.update_balance(user_id, 1)
        await status_msg.edit_text(f"❌ Ошибка: {str(e)}")
    
    finally:
        await state.clear()

@router.callback_query(F.data == "search_premium")
async def premium_search_start(callback: CallbackQuery, state: FSMContext):
    user = db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Сначала зарегистрируйтесь через /start", show_alert=True)
        return
    
    if user[3] not in ["premium", "vip"]:
        await callback.answer(
            "❌ Премиум-поиск только для Premium/VIP подписки!\n"
            "Оформите в разделе 'Прайс'",
            show_alert=True
        )
        return
    
    await callback.message.edit_text(
        "💎 **Премиум поиск**\n\n"
        "Введите данные для поиска:\n"
        "• ФИО\n"
        "• Телефон\n"
        "• Email\n"
        "• Адрес\n"
        "• VK ID\n"
        "• IP\n"
        "• ИНН\n"
        "• Паспорт\n"
        "• СНИЛС\n"
        "• Автономер\n"
        "• Telegram\n"
        "• VIN\n\n"
        "⚡ Будет выполнен опрос 6+ API источников:\n"
        "AnyScan → BIGBASE → JITLER → EASY API → NIGHTSEARCH → CERERA"
    )
    await state.set_state(SearchStates.waiting_premium_query)
    await callback.answer()

@router.message(SearchStates.waiting_premium_query)
async def process_premium_search(message: Message, state: FSMContext):
    query = message.text.strip()
    user_id = message.from_user.id
    
    if not query:
        await message.answer("❌ Введите корректные данные")
        return
    
    status_msg = await message.answer(
        "💎 **Премиум поиск запущен**\n\n"
        "🔄 Опрос API источников:\n"
        "1️⃣ AnyScan... ⏳\n"
        "2️⃣ BIGBASE... ⏳\n"
        "3️⃣ JITLER... ⏳\n"
        "4️⃣ EASY API... ⏳\n"
        "5️⃣ NIGHTSEARCH... ⏳\n"
        "6️⃣ CERERA... ⏳\n\n"
        "⏱️ Ожидайте, это может занять до 30 секунд"
    )
    
    try:
        result = await premium_engine.search(query)
        
        if not result:
            await status_msg.edit_text(
                "❌ **Премиум-поиск не дал результатов**\n\n"
                "Все API-источники недоступны или данные не найдены."
            )
            return
        
        html_report = generate_html_report(result)
        
        sources_used = result.get('sources', ['Неизвестно'])
        sources_text = " → ".join(sources_used)
        search_time = result.get('search_time', 0)
        
        result_text = (
            f"💎 **Результаты премиум-поиска**\n\n"
            f"👤 **Имя:** {result.get('name', 'Не найдено')}\n"
            f"📱 **Телефон:** {result.get('phone', 'Не найдено')}\n"
            f"📍 **Адрес:** {result.get('address', 'Не найдено')}\n"
            f"📧 **Email:** {result.get('email', 'Не найдено')}\n"
            f"🌐 **Соц. сети:** {result.get('social', 'Не найдено')}\n"
            f"💼 **Работа:** {result.get('work', 'Не найдено')}\n\n"
            f"🔍 **Использовано источников:** {len(sources_used)}\n"
            f"📋 **Источники:** {sources_text}\n"
            f"⏱️ **Время поиска:** {search_time:.2f} сек."
        )
        
        await status_msg.edit_text(result_text)
        
        await message.answer_document(
            document=types.BufferedInputFile(
                html_report.encode('utf-8'),
                filename=f"premium_report_{user_id}_{int(asyncio.get_event_loop().time())}.html"
            ),
            caption="💎 **Премиум-отчёт FISH OSINT**"
        )
        
        db.save_search_history(
            user_id,
            "premium",
            query,
            json.dumps(result, ensure_ascii=False)
        )
        
    except Exception as e:
        await status_msg.edit_text(f"❌ Ошибка: {str(e)}")
    
    finally:
        await state.clear()


# ==================== handlers/profile.py ====================
from aiogram import Router, types, F
from aiogram.types import Message, CallbackQuery
from database import db

router = Router()

@router.callback_query(F.data == "menu_profile")
async def profile(callback: CallbackQuery):
    user = db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Ошибка", show_alert=True)
        return
    
    referal_link = f"https://t.me/fish_osint_bot?start={callback.from_user.id}"
    
    text = f"""
👤 **Профиль**

🆔 ID: `{user[0]}`
📛 Имя: {user[2] or 'не указано'}
💳 Подписка: {user[3].upper()}
📊 Баланс: {user[4]} запросов
🔗 Реферальная ссылка: `{referal_link}`
"""
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="📋 История поиска", callback_data="profile_history")],
        [types.InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()

@router.callback_query(F.data == "profile_history")
async def profile_history(callback: CallbackQuery):
    history = db.get_user_history(callback.from_user.id, 10)
    
    if not history:
        await callback.answer("История поиска пуста", show_alert=True)
        return
    
    text = "📋 **Последние 10 поисков:**\n\n"
    for i, (search_type, query, created_at) in enumerate(history, 1):
        text += f"{i}. {search_type.upper()}: {query}\n   {created_at}\n\n"
    
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔙 Назад", callback_data="menu_profile")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


# ==================== handlers/pricing.py ====================
from aiogram import Router, types, F
from aiogram.types import Message, CallbackQuery
from config import PRICES, PAYMENT_METHODS, BANNER_PATH

router = Router()

@router.callback_query(F.data == "menu_pricing")
async def pricing(callback: CallbackQuery):
    try:
        with open(BANNER_PATH, "rb") as photo:
            await callback.message.answer_photo(photo, caption="💰 **Прайс-лист FISH OSINT**")
    except:
        await callback.message.answer("💰 **Прайс-лист FISH OSINT**")
    
    text = """
📋 **Стандарт:**
• 100 запросов - бесплатно при регистрации
• Дополнительные запросы: 50 ₽/запрос

💎 **Premium:**
• 500 запросов
• Доступ к премиум-поиску
• Все API источники
• Цена: 2990 ₽

👑 **VIP:**
• 1500 запросов
• Премиум-поиск
• Приоритетная обработка
• Цена: 7990 ₽

**Способы оплаты:**
"""
    for method in PAYMENT_METHODS:
        text += f"• {method}\n"
    
    text += """
\n💳 Для оплаты свяжитесь с @support_fish_bot"""
    
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
    ])
    await callback.message.answer(text, reply_markup=keyboard)
    await callback.answer()


# ==================== handlers/activation.py ====================
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from database import db

router = Router()

class ActivationStates(StatesGroup):
    waiting_code = State()

@router.callback_query(F.data == "menu_activation")
async def activation(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "🎟️ **Активация промокода**\n\n"
        "Введите промокод для активации:"
    )
    await state.set_state(ActivationStates.waiting_code)
    await callback.answer()

@router.message(ActivationStates.waiting_code)
async def process_activation(message: Message, state: FSMContext):
    code = message.text.strip()
    user_id = message.from_user.id
    
    # Здесь логика проверки промокода
    # Заглушка
    await message.answer(f"✅ Промокод {code} активирован! Начислено 10 запросов.")
    db.update_balance(user_id, 10)
    await state.clear()


# ==================== handlers/admin.py ====================
from aiogram import Router, types, F
from aiogram.types import Message, CallbackQuery
from database import db
from config import ADMIN_IDS
import random
import string

router = Router()

def is_admin(user_id: int) -> bool:
    user = db.get_user(user_id)
    if not user:
        return False
    return user[6] == 1 or user_id in ADMIN_IDS

@router.message(F.text == "/admin")
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Доступ запрещён!")
        return
    
    text = """
👑 **Админ-панель FISH OSINT**

Выберите действие:
• 👥 Управление пользователями
• 🎟️ Промокоды
• 📊 Статистика
• 🎁 Начислить запросы
"""
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users")],
        [types.InlineKeyboardButton(text="🎟️ Промокоды", callback_data="admin_promo")],
        [types.InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [types.InlineKeyboardButton(text="🎁 Начислить запросы", callback_data="admin_add_balance")],
        [types.InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
    ])
    await message.answer(text, reply_markup=keyboard)

@router.callback_query(F.data == "admin_users")
async def admin_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Доступ запрещён!", show_alert=True)
        return
    
    users = db.get_all_users()
    text = "📋 **Список пользователей:**\n\n"
    for user in users[:20]:
        text += f"🆔 {user[0]} | @{user[1] or 'без username'} | {user[3]} | Баланс: {user[4]}\n"
    
    if len(users) > 20:
        text += f"\n... и ещё {len(users) - 20} пользователей"
    
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔙 Назад", callback_data="admin_back")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()

@router.callback_query(F.data == "admin_promo")
async def admin_promo(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Доступ запрещён!", show_alert=True)
        return
    
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    await callback.message.edit_text(
        f"🎟️ **Создан промокод:**\n\n"
        f"Код: `{code}`\n"
        f"Награда: 10 запросов\n\n"
        f"Отправьте этот код пользователю для активации.",
        reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="🔙 Назад", callback_data="admin_back")]
        ])
    )
    await callback.answer()

@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Доступ запрещён!", show_alert=True)
        return
    
    total_searches, total_users = db.get_search_stats()
    all_users = db.get_all_users()
    
    text = f"""
📊 **Статистика FISH OSINT**

👥 Всего пользователей: {len(all_users)}
🔍 Всего поисков: {total_searches}
👤 Уникальных пользователей: {total_users}
"""
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔙 Назад", callback_data="admin_back")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()

@router.callback_query(F.data == "admin_add_balance")
async def admin_add_balance(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Доступ запрещён!", show_alert=True)
        return
    
    await callback.message.edit_text(
        "🎁 **Начисление запросов**\n\n"
        "Введите ID пользователя и количество запросов через пробел\n"
        "Пример: `123456789 50`",
        reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="🔙 Назад", callback_data="admin_back")]
        ])
    )
    await callback.answer()

@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery):
    await admin_panel(callback.message)


# ==================== utils/bigbase_client.py ====================
import aiohttp
import asyncio
from typing import Dict, Optional, Any

class BigBaseClient:
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search(self, query: str, method: str = "search") -> Optional[Dict[str, Any]]:
        try:
            params = {
                "apikey": self.api_key,
                "method": method,
                "query": query,
            }
            
            async with self.session.get(
                f"{self.base_url}/{method}",
                params=params,
                timeout=15
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    if data.get("status") == "success" or data.get("result"):
                        return self._parse_response(data)
                    else:
                        print(f"BIGBASE ошибка: {data.get('message', 'Неизвестная ошибка')}")
                        return None
                else:
                    print(f"BIGBASE HTTP ошибка: {response.status}")
                    return None
                    
        except asyncio.TimeoutError:
            print("BIGBASE таймаут")
            return None
        except Exception as e:
            print(f"BIGBASE исключение: {str(e)}")
            return None
    
    def _parse_response(self, data: Dict) -> Dict[str, Any]:
        result = data.get("result", {})
        parsed = {
            "name": result.get("name") or result.get("full_name") or result.get("fio") or "",
            "phone": result.get("phone") or result.get("phones") or result.get("mobile") or "",
            "address": result.get("address") or result.get("addresses") or result.get("location") or "",
            "email": result.get("email") or result.get("emails") or "",
            "social": self._extract_social(result),
            "work": result.get("work") or result.get("company") or result.get("job") or "",
            "raw_data": result,
            "source": "BIGBASE"
        }
        return parsed
    
    def _extract_social(self, data: Dict) -> str:
        socials = []
        if data.get("vk"):
            socials.append(f"VK: {data['vk']}")
        if data.get("telegram"):
            socials.append(f"Telegram: {data['telegram']}")
        if data.get("instagram"):
            socials.append(f"Instagram: {data['instagram']}")
        if data.get("facebook"):
            socials.append(f"Facebook: {data['facebook']}")
        if data.get("social") and isinstance(data["social"], list):
            socials.extend(data["social"])
        return ", ".join(socials) if socials else "Не найдено"
    
    async def check_balance(self) -> Optional[int]:
        try:
            params = {
                "apikey": self.api_key,
                "method": "balance"
            }
            
            async with self.session.get(
                f"{self.base_url}/balance",
                params=params,
                timeout=10
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("balance", 0)
                return None
        except:
            return None

bigbase = BigBaseClient(
    api_key=BIGBASE_API_KEY,
    base_url=BIGBASE_URL
)


# ==================== utils/premium_api_clients.py ====================
import aiohttp
import asyncio
import json
from typing import Dict, Optional, Any, List

class PremiumAPIClient:
    def __init__(self, name: str, url: str, api_key: str):
        self.name = name
        self.url = url
        self.api_key = api_key
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search(self, query: str, query_type: str = "auto") -> Optional[Dict]:
        raise NotImplementedError


class AnyScanClient(PremiumAPIClient):
    async def search(self, query: str, query_type: str = "auto") -> Optional[Dict]:
        try:
            params = {
                "apikey": self.api_key,
                "query": query,
                "type": query_type
            }
            
            async with self.session.get(
                f"{self.url}/search",
                params=params,
                timeout=15
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if data and data.get("status") == "success":
                        return self._parse_response(data)
                return None
        except Exception as e:
            print(f"AnyScan ошибка: {str(e)}")
            return None
    
    def _parse_response(self, data: Dict) -> Dict:
        result = data.get("result", {})
        return {
            "name": result.get("name") or result.get("fullname") or "",
            "phone": result.get("phone") or result.get("phones") or "",
            "address": result.get("address") or result.get("addresses") or "",
            "email": result.get("email") or result.get("emails") or "",
            "social": self._extract_social(result),
            "work": result.get("work") or result.get("company") or "",
            "raw_data": result,
            "source": "AnyScan"
        }
    
    def _extract_social(self, data: Dict) -> str:
        socials = []
        for key in ["vk", "telegram", "instagram", "facebook", "twitter"]:
            if data.get(key):
                socials.append(f"{key.upper()}: {data[key]}")
        return ", ".join(socials) if socials else "Не найдено"


class JitlerClient(PremiumAPIClient):
    async def search(self, query: str, query_type: str = "search") -> Optional[Dict]:
        try:
            params = {
                "apikey": self.api_key,
                "method": query_type,
                "q": query
            }
            
            async with self.session.get(
                f"{self.url}/api",
                params=params,
                timeout=15
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if data and data.get("success"):
                        return self._parse_response(data)
                return None
        except Exception as e:
            print(f"JITLER ошибка: {str(e)}")
            return None
    
    def _parse_response(self, data: Dict) -> Dict:
        result = data.get("data", {})
        return {
            "name": result.get("name") or result.get("full_name") or "",
            "phone": result.get("phone") or result.get("mobile") or "",
            "address": result.get("address") or result.get("location") or "",
            "email": result.get("email") or "",
            "social": self._extract_social(result),
            "work": result.get("work") or result.get("job") or "",
            "raw_data": result,
            "source": "JITLER"
        }
    
    def _extract_social(self, data: Dict) -> str:
        socials = []
        for key in ["vk", "telegram", "instagram", "facebook"]:
            if data.get(key):
                socials.append(f"{key.upper()}: {data[key]}")
        return ", ".join(socials) if socials else "Не найдено"


class EasyAPIClient(PremiumAPIClient):
    def __init__(self, name: str, url: str, api_key: str):
        super().__init__(name, url, api_key)
        self.query_types = {
            "phone": "phone",
            "email": "email",
            "ip": "ip",
            "vk": "vk",
            "inn": "inn",
            "passport": "passport",
            "snils": "snils",
            "fio": "fio",
            "ogrn": "ogrn",
            "company": "company",
            "address": "address",
            "car": "car",
            "nick": "nick",
            "telegram": "telegram",
            "vin": "vin",
            "password": "password"
        }
    
    async def search(self, query: str, query_type: str = "auto") -> Optional[Dict]:
        try:
            if query_type == "auto":
                query_type = self._detect_query_type(query)
            
            if query_type not in self.query_types:
                return None
            
            params = {
                "api_key": self.api_key,
                self.query_types[query_type]: query
            }
            
            async with self.session.get(
                f"{self.url}/search",
                params=params,
                timeout=15
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if data and data.get("success") or data.get("result"):
                        return self._parse_response(data)
                return None
        except Exception as e:
            print(f"EASY API ошибка: {str(e)}")
            return None
    
    def _detect_query_type(self, query: str) -> str:
        query = query.strip()
        if any(x in query for x in ['+', '7', '8']) and len(query.replace('+', '').replace(' ', '')) >= 10:
            return "phone"
        if '@' in query and '.' in query:
            return "email"
        if query.count('.') == 3 and all(x.isdigit() for x in query.split('.')):
            return "ip"
        if query.startswith('id') or query.isdigit():
            return "vk"
        if query.isdigit() and len(query) in [10, 12]:
            return "inn"
        if query.startswith('@'):
            return "telegram"
        if len(query) == 17 and not query.isdigit():
            return "vin"
        if len(query) >= 6 and any(c.isdigit() for c in query) and any(c.isalpha() for c in query):
            return "car"
        return "fio"
    
    def _parse_response(self, data: Dict) -> Dict:
        result = data.get("result", {}) or data.get("data", {})
        return {
            "name": result.get("name") or result.get("fullname") or result.get("fio") or "",
            "phone": result.get("phone") or result.get("phones") or "",
            "address": result.get("address") or result.get("addresses") or result.get("location") or "",
            "email": result.get("email") or result.get("emails") or "",
            "social": self._extract_social(result),
            "work": result.get("work") or result.get("company") or result.get("job") or "",
            "raw_data": result,
            "source": "EASY API"
        }
    
    def _extract_social(self, data: Dict) -> str:
        socials = []
        for key in ["vk", "telegram", "instagram", "facebook"]:
            if data.get(key):
                socials.append(f"{key.upper()}: {data[key]}")
        return ", ".join(socials) if socials else "Не найдено"


class NightSearchClient(PremiumAPIClient):
    async def search(self, query: str, query_type: str = "search") -> Optional[Dict]:
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            params = {"q": query}
            
            async with self.session.get(
                f"{self.url}/api/search",
                headers=headers,
                params=params,
                timeout=15
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if data and data.get("status") == "success":
                        return self._parse_response(data)
                return None
        except Exception as e:
            print(f"NIGHTSEARCH ошибка: {str(e)}")
            return None
    
    def _parse_response(self, data: Dict) -> Dict:
        result = data.get("result", {})
        return {
            "name": result.get("name") or result.get("full_name") or "",
            "phone": result.get("phone") or result.get("phones") or "",
            "address": result.get("address") or result.get("addresses") or "",
            "email": result.get("email") or result.get("emails") or "",
            "social": self._extract_social(result),
            "work": result.get("work") or result.get("job") or "",
            "raw_data": result,
            "source": "NIGHTSEARCH"
        }
    
    def _extract_social(self, data: Dict) -> str:
        socials = []
        for key in ["vk", "telegram", "instagram", "facebook", "twitter"]:
            if data.get(key):
                socials.append(f"{key.upper()}: {data[key]}")
        return ", ".join(socials) if socials else "Не найдено"


class CereraClient(PremiumAPIClient):
    async def search(self, query: str, query_type: str = "search") -> Optional[Dict]:
        try:
            headers = {
                "X-API-Key": self.api_key,
                "Content-Type": "application/json"
            }
            
            params = {"q": query, "type": query_type}
            
            async with self.session.get(
                f"{self.url}/api/v1/search",
                headers=headers,
                params=params,
                timeout=15
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if data and data.get("success"):
                        return self._parse_response(data)
                return None
        except Exception as e:
            print(f"CERERA ошибка: {str(e)}")
            return None
    
    def _parse_response(self, data: Dict) -> Dict:
        result = data.get("data", {})
        return {
            "name": result.get("name") or result.get("fullname") or "",
            "phone": result.get("phone") or result.get("mobile") or "",
            "address": result.get("address") or result.get("location") or "",
            "email": result.get("email") or "",
            "social": self._extract_social(result),
            "work": result.get("work") or result.get("company") or "",
            "raw_data": result,
            "source": "CERERA"
        }
    
    def _extract_social(self, data: Dict) -> str:
        socials = []
        for key in ["vk", "telegram", "instagram", "facebook"]:
            if data.get(key):
                socials.append(f"{key.upper()}: {data[key]}")
        return ", ".join(socials) if socials else "Не найдено"


# ==================== utils/premium_search_engine.py ====================
import asyncio
from typing import Dict, Optional, List, Any
from datetime import datetime
from .premium_api_clients import (
    AnyScanClient,
    JitlerClient,
    EasyAPIClient,
    NightSearchClient,
    CereraClient
)
from .bigbase_client import bigbase
from config import PREMIUM_API_QUEUE

class PremiumSearchEngine:
    def __init__(self):
        self.clients = []
        self._init_clients()
    
    def _init_clients(self):
        for api_config in PREMIUM_API_QUEUE:
            name = api_config["name"]
            url = api_config["url"]
            key = api_config["key"]
            
            if name == "AnyScan":
                self.clients.append(AnyScanClient(name, url, key))
            elif name == "JITLER":
                self.clients.append(JitlerClient(name, url, key))
            elif name == "EASY API":
                self.clients.append(EasyAPIClient(name, url, key))
            elif name == "NIGHTSEARCH":
                self.clients.append(NightSearchClient(name, url, key))
            elif name == "CERERA":
                self.clients.append(CereraClient(name, url, key))
            elif name == "BIGBASE":
                pass
    
    async def search(self, query: str, query_type: str = "auto", timeout: int = 30) -> Optional[Dict]:
        start_time = datetime.now()
        results = []
        
        print("🔍 Премиум поиск: пробуем BIGBASE...")
        bigbase_result = await bigbase.search(query)
        if bigbase_result:
            bigbase_result["source"] = "BIGBASE (Premium)"
            bigbase_result["api_used"] = "BIGBASE"
            results.append(bigbase_result)
            print("✅ BIGBASE вернул результат")
        
        for client in self.clients:
            try:
                elapsed = (datetime.now() - start_time).total_seconds()
                if elapsed > timeout:
                    print(f"⏱️ Таймаут {timeout} сек, прекращаем поиск")
                    break
                
                print(f"🔍 Пробуем {client.name}...")
                
                result = await asyncio.wait_for(
                    client.search(query, query_type),
                    timeout=10
                )
                
                if result:
                    result["api_used"] = client.name
                    results.append(result)
                    print(f"✅ {client.name} вернул результат")
                    
                    if self._is_quality_result(result):
                        print(f"⭐ Получен качественный результат от {client.name}")
                        break
                    
            except asyncio.TimeoutError:
                print(f"⏱️ Таймаут {client.name}")
            except Exception as e:
                print(f"❌ Ошибка {client.name}: {str(e)}")
        
        if not results:
            return None
        
        merged = self._merge_results(results)
        merged["search_time"] = (datetime.now() - start_time).total_seconds()
        merged["sources_used"] = [r.get("api_used") for r in results if r.get("api_used")]
        
        return merged
    
    def _is_quality_result(self, result: Dict) -> bool:
        fields = ["name", "phone", "address", "email"]
        filled = sum(1 for field in fields if result.get(field))
        return filled >= 3
    
    def _merge_results(self, results: List[Dict]) -> Dict:
        merged = {}
        
        for field in ["name", "phone", "address", "email", "social", "work"]:
            values = []
            for result in results:
                if result.get(field):
                    values.append(result[field])
            
            if values:
                merged[field] = max(values, key=len)
            else:
                merged[field] = ""
        
        merged["raw_data"] = {
            f"source_{i+1}": result.get("raw_data", {})
            for i, result in enumerate(results)
        }
        
        merged["sources"] = [r.get("source") for r in results if r.get("source")]
        merged["source"] = " + ".join(merged["sources"])
        
        return merged

premium_engine = PremiumSearchEngine()


# ==================== utils/api_client.py ====================
from .bigbase_client import bigbase
from .premium_search_engine import premium_engine

async def search_api(query: str, api_type: str = "standard"):
    if api_type == "premium":
        return await premium_engine.search(query)
    else:
        try:
            result = await bigbase.search(query)
            if result:
                result["search_type"] = "standard"
            return result
        except Exception as e:
            print(f"Ошибка стандартного поиска: {str(e)}")
            return None


# ==================== utils/report_generator.py ====================
from typing import Dict, Any, List
from datetime import datetime

class ReportGenerator:
    """Генератор HTML-отчётов в стиле FISH OSINT"""
    
    @staticmethod
    def generate_html_report(data: Dict[str, Any]) -> str:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        query = data.get('query', '')
        total_records = data.get('total_records', 0)
        source_count = data.get('source_count', 0)
        groups = data.get('groups', {})
        profile = data.get('profile', [])
        profile_all = data.get('profile_all', [])
        addresses = data.get('addresses', [])
        social_profiles = data.get('social_profiles', [])
        banks = data.get('banks', [])
        crossings = data.get('crossings', [])
        phonebook_names = data.get('phonebook_names', [])
        
        profile_html = ReportGenerator._render_profile(profile, profile_all)
        addresses_html = ReportGenerator._render_addresses(addresses)
        social_html = ReportGenerator._render_social_profiles(social_profiles)
        banks_html = ReportGenerator._render_banks(banks)
        phonebook_html = ReportGenerator._render_phonebook(phonebook_names)
        crossings_html = ReportGenerator._render_crossings(crossings)
        sources_html = ReportGenerator._render_sources(groups)
        stats = ReportGenerator._calculate_stats(data)
        
        return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>FISH OSINT</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
{ReportGenerator._get_styles()}
</style>
</head>
<body>
<div id="app">
  <div class="main">
    <header class="topbar">
      <div class="topbar-logo">
        <span class="topbar-brand">FISH OSINT</span>
      </div>
      <span class="topbar-date">{timestamp}</span>
      <div class="topbar-status done">
        <span style="width:7px;height:7px;border-radius:50%;background:var(--green);flex-shrink:0"></span>
        <span>Завершён</span>
      </div>
    </header>
    <div class="content">
      <div class="request-card status-success" id="request-card">
        <div class="request-header">
          <span class="request-title">Информация о запросе</span>
          <span class="request-status">
            <span class="request-status-dot"></span>
            <span>Завершён</span>
          </span>
        </div>
        <div class="request-query-wrap">
          <div class="request-query" id="requestQueryText">{query}</div>
        </div>
        <div class="request-meta-row">
          <div class="request-meta">
            <span class="request-meta-label">Время запроса</span>
            <span class="request-meta-value">{timestamp}</span>
          </div>
          <div class="request-meta">
            <span class="request-meta-label">Источников</span>
            <span class="request-meta-value">{source_count}</span>
          </div>
          <div class="request-meta">
            <span class="request-meta-label">Записей</span>
            <span class="request-meta-value">{total_records}</span>
          </div>
        </div>
      </div>

      {ReportGenerator._render_coverage(stats)}
      {profile_html}
      {phonebook_html}
      {social_html}
      {banks_html}
      {addresses_html}
      {crossings_html}
      {sources_html}
    </div>
  </div>
</div>
<script>
{ReportGenerator._get_scripts()}
</script>
</body>
</html>'''

    @staticmethod
    def _get_styles() -> str:
        return """
:root {
  --bg: #0B0B11;
  --bg-card: #111118;
  --surface: rgba(255,255,255,0.035);
  --surface-2: rgba(255,255,255,0.055);
  --border: rgba(255,255,255,0.07);
  --border-hover: rgba(255,255,255,0.14);
  --cyan: #00D4FF;
  --cyan-dim: rgba(0,212,255,0.08);
  --green: #22C55E;
  --green-dim: rgba(34,197,94,0.16);
  --red: #EF4444;
  --yellow: #F59E0B;
  --mark: #F5D100;
  --text: #F0F0F5;
  --text-2: #C8CBD0;
  --text-3: #9CA3AF;
  --text-4: #6B7280;
  --text-5: #4B5563;
  --radius: 14px;
  --radius-sm: 8px;
  --font: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:var(--font);background:var(--bg);color:var(--text);line-height:1.6;min-height:100vh;-webkit-font-smoothing:antialiased}
.main{flex:1;min-width:0;display:flex;flex-direction:column}
.topbar{position:sticky;top:0;z-index:100;height:56px;background:var(--bg);border-bottom:1px solid var(--border);display:flex;align-items:center;padding:0 28px;gap:16px;flex-shrink:0}
.topbar-brand{font-size:18px;font-weight:700;letter-spacing:-0.3px;color:var(--text)}
.topbar-date{font-size:12px;color:var(--text-5);white-space:nowrap;flex-shrink:0;margin-left:auto}
.topbar-status{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:500;color:var(--text-4);white-space:nowrap;flex-shrink:0}
.content{flex:1;padding:32px 40px 80px;width:100%}
.request-card{position:relative;background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius);padding:20px 24px;margin-bottom:24px;overflow:hidden}
.request-card.status-success{--_status-color:var(--green-dim)}
.request-card::before{content:"";position:absolute;inset:-40%;background:radial-gradient(ellipse at top left,var(--_status-color,var(--cyan-dim)) 0%,transparent 60%);filter:blur(40px);opacity:0.55;pointer-events:none;z-index:0}
.request-card>*{position:relative;z-index:1}
.request-header{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:14px;flex-wrap:wrap}
.request-title{font-size:11px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;color:var(--text-4)}
.request-status{display:inline-flex;align-items:center;gap:8px;padding:5px 12px;border-radius:20px;background:var(--surface);font-size:12px;font-weight:600;color:var(--text-2)}
.request-status-dot{width:8px;height:8px;border-radius:50%;background:var(--green)}
.request-query-wrap{display:flex;align-items:center;gap:10px;padding:12px 16px;background:rgba(0,0,0,0.25);border:1px solid var(--border);border-radius:10px;margin-bottom:14px}
.request-query{flex:1;font-family:ui-monospace,Menlo,monospace;font-size:14px;font-weight:600;color:var(--text);word-break:break-all;cursor:pointer;transition:color 0.15s}
.request-query:hover{color:var(--cyan)}
.request-meta-row{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}
.request-meta{display:flex;flex-direction:column;gap:3px}
.request-meta-label{font-size:10px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:var(--text-5)}
.request-meta-value{font-size:15px;font-weight:700;color:var(--text)}
.card{background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius);margin-bottom:24px;overflow:hidden}
.card-head{display:flex;align-items:center;gap:12px;padding:14px 20px;cursor:pointer;user-select:none;transition:background 0.15s}
.card-head:hover{background:rgba(255,255,255,0.02)}
.card-chev{color:var(--text-5);transition:transform 0.2s ease,color 0.15s;flex-shrink:0;display:flex}
.card.collapsed .card-chev{transform:rotate(-90deg)}
.card.collapsed .card-body{display:none}
.card-title{flex:1;font-size:15px;font-weight:700;color:var(--text);letter-spacing:-0.2px}
.card-count{min-width:28px;height:24px;padding:0 9px;border-radius:12px;background:var(--cyan-dim);font-size:12px;font-weight:700;color:var(--cyan);display:flex;align-items:center;justify-content:center;flex-shrink:0}
.card-body{padding:4px 24px 22px}
.profile-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px 28px}
.profile-field{display:flex;flex-direction:column;gap:3px}
.profile-label{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;color:var(--text-4)}
.profile-value{font-size:15px;font-weight:600;color:var(--text);cursor:pointer;padding:2px 0;border-radius:4px;transition:color 0.15s;word-break:break-word}
.profile-value:hover{color:var(--cyan)}
.confidence-ticks{display:flex;flex-wrap:wrap;align-items:center;gap:3px;margin-top:6px}
.conf-tick{width:12px;height:4px;border-radius:2px;background:var(--surface-2);transition:background 0.2s}
.conf-tick.on{background:linear-gradient(90deg,var(--cyan),var(--green))}
.conf-num{margin-left:6px;font-size:10px;font-weight:700;color:var(--text-5);letter-spacing:0.04em}
.profile-subgroup{margin-top:18px;padding-top:16px;border-top:1px dashed var(--border)}
.profile-subgroup-title{font-size:11px;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;color:var(--text-4);margin-bottom:12px}
.profile-values-list{display:flex;flex-direction:column;gap:6px}
.profile-value-item{display:flex;align-items:baseline;gap:10px;padding:4px 0;cursor:pointer;border-radius:4px;transition:color 0.15s}
.profile-value-item .pv-text{font-size:14px;font-weight:500;color:var(--text);word-break:break-word}
.profile-value-item:hover .pv-text{color:var(--cyan)}
.profile-value-item .pv-count{font-size:11px;font-weight:600;color:var(--text-5);flex-shrink:0}
.cov-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}
.cov-tile{display:flex;align-items:center;gap:10px;padding:12px 14px;border-radius:var(--radius-sm);background:var(--surface);border:1px solid var(--border);font-size:13px;font-weight:600;transition:border-color 0.15s,background 0.15s}
.cov-tile.ok{border-color:rgba(34,197,94,0.3);background:var(--green-dim)}
.cov-tile.empty{color:var(--text-5)}
.cov-mark{width:18px;height:18px;flex-shrink:0;display:inline-flex;align-items:center;justify-content:center}
.cov-tile.ok .cov-mark{color:var(--green)}
.cov-tile.empty .cov-mark{color:var(--text-5);opacity:0.5}
.cov-name{flex:1;min-width:0;color:var(--text);letter-spacing:-0.1px}
.cov-tile.empty .cov-name{color:var(--text-5)}
.cov-num{flex-shrink:0;font-size:11px;font-weight:700;color:var(--green);padding:2px 8px;border-radius:10px;background:color-mix(in srgb,var(--green) 14%,transparent);font-variant-numeric:tabular-nums}
.cov-pct{margin-left:8px;font-size:12px;font-weight:700;color:var(--cyan);padding:2px 8px;border-radius:10px;background:var(--cyan-dim)}
.pn-chips{display:flex;flex-wrap:wrap;gap:8px}
.pn-chip{display:inline-flex;align-items:center;padding:5px 12px;border-radius:16px;background:var(--surface);border:1px solid var(--border);font-size:13px;font-weight:500;color:var(--text-2);cursor:pointer;transition:all 0.15s;word-break:break-word;max-width:100%}
.pn-chip:hover{border-color:rgba(0,212,255,0.3);background:var(--cyan-dim);color:var(--cyan)}
.pn-tags-section{margin-bottom:14px;padding-bottom:12px;border-bottom:1px dashed var(--border)}
.pn-tags-title{font-size:11px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:var(--text-5);margin-bottom:8px}
.pn-tags{display:flex;flex-wrap:wrap;gap:6px}
.pn-tag{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:14px;border:1px solid var(--border);background:var(--surface);color:var(--text-3);font-size:12px;font-weight:600;cursor:pointer;font-family:var(--font);transition:all 0.15s}
.pn-tag:hover{background:var(--surface-2);color:var(--text);border-color:var(--border-hover)}
.pn-tag-count{font-size:10px;font-weight:700;padding:1px 6px;border-radius:8px;background:var(--surface-2);color:var(--text-5)}
.pn-noise-section[hidden]{display:none}
.pn-noise-title{font-size:11px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:var(--text-5);margin-bottom:8px}
.pn-noise-toggle{font-size:11px;font-weight:600;padding:0 8px;min-width:28px;flex-shrink:0;width:30px;height:30px;border-radius:8px;display:flex;align-items:center;justify-content:center;color:var(--text-4);background:var(--surface);border:1px solid var(--border);transition:all 0.15s}
.pn-noise-toggle:hover{color:var(--cyan);border-color:rgba(0,212,255,0.3);background:var(--surface-2)}
.social-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
@media(max-width:720px){.social-grid{grid-template-columns:1fr}}
.social-card-mini{background:var(--surface);border:1px solid var(--border);border-radius:12px;transition:border-color 0.15s;position:relative;overflow:hidden}
.social-card-mini:hover{border-color:var(--border-hover)}
.social-card-head{display:flex;align-items:flex-start;gap:12px;padding:12px 14px}
.social-avatar{position:relative;flex-shrink:0;width:44px;height:44px;border-radius:50%;background:var(--surface-2);display:flex;align-items:center;justify-content:center;color:var(--text-4);overflow:hidden}
.social-avatar>img{width:100%;height:100%;object-fit:cover;border-radius:50%}
.social-avatar-ico{padding:8px}
.social-avatar-ico svg{width:100%;height:100%}
.social-net-badge{position:absolute;bottom:-3px;right:-3px;width:20px;height:20px;border-radius:50%;background:var(--bg-card);border:2px solid var(--bg-card);display:flex;align-items:center;justify-content:center;box-shadow:0 2px 6px rgba(0,0,0,0.35);overflow:hidden}
.social-net-badge svg{width:14px;height:14px;display:block}
.social-card-mini.has-photo .social-net-badge{display:flex}
.social-net-badge-fav>img{width:100%;height:100%;border-radius:50%;display:block}
.social-meta{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
.social-net{display:flex;align-items:center;gap:6px}
.social-net-label{font-size:10px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:var(--text-4)}
.social-merge-badge{display:inline-block;margin-left:6px;padding:1px 6px;border-radius:8px;background:var(--surface-2);color:var(--text-3);font-size:10px;font-weight:700}
.social-name{font-size:14px;font-weight:700;color:var(--text);cursor:pointer;word-break:break-word;transition:color 0.15s}
.social-name:hover{color:var(--cyan)}
.social-sub{font-family:ui-monospace,Menlo,monospace;font-size:12px;color:var(--text-3);cursor:pointer;word-break:break-all;transition:color 0.15s}
.social-sub:hover{color:var(--cyan)}
.social-toggle{flex-shrink:0;width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;background:var(--surface-2);color:var(--text-3);transition:all 0.15s,transform 0.2s}
.social-toggle:hover{background:var(--cyan-dim);color:var(--cyan)}
.social-card-mini.expanded .social-toggle{transform:rotate(180deg);background:var(--cyan-dim);color:var(--cyan)}
.social-details{display:none;border-top:1px solid var(--border);background:rgba(0,0,0,0.08);padding:8px 14px}
.social-card-mini.expanded .social-details{display:block}
.social-detail-row{display:flex;gap:10px;align-items:baseline;padding:5px 0;border-bottom:1px dashed rgba(255,255,255,0.04)}
.social-detail-row:last-child{border-bottom:none}
.social-detail-key{flex-shrink:0;width:130px;font-size:10px;font-weight:600;text-transform:uppercase;letter-spacing:0.04em;color:var(--text-5)}
.social-detail-val{flex:1;min-width:0;font-size:12px;color:var(--text);word-break:break-word;cursor:pointer;transition:color 0.15s}
.social-detail-val:hover{color:var(--cyan)}
.social-open{flex-shrink:0;width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;background:var(--surface-2);color:var(--text-3);text-decoration:none;font-size:14px;font-weight:700;transition:all 0.15s}
.social-open:hover{background:var(--cyan-dim);color:var(--cyan)}
.bank-avatar-letter{background:linear-gradient(135deg,var(--cyan),#6366F1);color:#fff;font-weight:800;font-size:18px;letter-spacing:-0.5px;text-transform:uppercase}
.bank-avatar-letter img{display:none}
.bank-site-link{text-decoration:none;transition:color 0.15s}
.bank-site-link:hover{color:var(--cyan);text-decoration:underline}
.addr-list{display:flex;flex-direction:column;gap:14px}
.addr-group{display:flex;flex-direction:column;gap:6px}
.addr-group-title{font-size:12px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:var(--text);display:flex;align-items:center;gap:8px}
.addr-group-count{font-size:10px;color:var(--text-4);background:var(--surface-2);padding:1px 6px;border-radius:8px}
.addr-group-items{display:flex;flex-direction:column;gap:2px}
.addr-item{padding:8px 12px;border-radius:8px;cursor:pointer;transition:background 0.15s}
.addr-item:hover{background:rgba(255,255,255,0.03)}
.addr-row{display:flex;align-items:baseline;gap:10px}
.addr-count{flex-shrink:0;font-size:11px;font-weight:700;color:var(--text-4);padding:2px 8px;border-radius:10px;background:var(--surface)}
.addr-map-btn{flex-shrink:0;display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:8px;background:var(--surface);color:var(--text-3);text-decoration:none;transition:background 0.15s,color 0.15s;margin-right:4px}
.addr-map-btn:hover{background:var(--surface-2);color:var(--cyan)}
.addr-link{color:var(--text);text-decoration:none;font-size:14px;font-weight:500;word-break:break-word;cursor:pointer;transition:color 0.15s;display:block}
.addr-item:hover .addr-link{color:var(--cyan)}
.addr-meta{font-size:11px;color:var(--text-5);margin-top:2px}
.source-group{margin-bottom:32px;scroll-margin-top:calc(56px + 16px)}
.source-head{position:sticky;top:56px;z-index:10;display:flex;align-items:center;gap:14px;padding:14px 16px;background:var(--bg);border-bottom:1px solid var(--border);cursor:pointer;transition:background 0.15s}
.source-head:hover{background:rgba(255,255,255,0.015)}
.source-head:hover .source-name{color:var(--cyan)}
.source-chevron{color:var(--text-5);transition:transform 0.2s ease,color 0.15s;flex-shrink:0;display:flex}
.source-head:hover .source-chevron{color:var(--cyan)}
.source-group.collapsed .source-chevron{transform:rotate(-90deg)}
.source-group.collapsed .source-body{display:none}
.source-name{font-size:20px;font-weight:700;color:var(--text);letter-spacing:-0.3px;transition:color 0.15s;word-break:break-word}
.source-count{min-width:30px;height:28px;padding:0 10px;border-radius:14px;background:var(--cyan-dim);font-size:13px;font-weight:700;color:var(--cyan);display:flex;align-items:center;justify-content:center;flex-shrink:0}
.record-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(480px,1fr));gap:14px;padding-top:18px}
.record-card{background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;transition:border-color 0.2s}
.record-card:hover{border-color:var(--border-hover)}
.record-row{display:flex;align-items:baseline;padding:9px 20px;gap:12px;border-bottom:1px solid rgba(255,255,255,0.025);cursor:pointer;transition:background 0.1s}
.record-row:last-child{border-bottom:none}
.record-row:hover{background:rgba(255,255,255,0.02)}
.rk{flex-shrink:0;width:180px;font-size:12px;font-weight:600;color:var(--text-4)}
.rv{flex:1;font-size:14px;font-weight:500;color:var(--text);word-break:break-word;min-width:0;line-height:1.5}
.rv.empty{color:var(--text-5);font-style:italic;font-weight:400}
.cross-group{margin-bottom:24px}
.cross-group:last-child{margin-bottom:0}
.cross-group-title{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px 14px;padding:10px 12px;margin-bottom:8px;background:var(--surface);border:1px solid var(--border);border-radius:10px}
.cross-fio{font-size:15px;font-weight:700;color:var(--text);cursor:pointer;transition:color 0.15s}
.cross-fio:hover{color:var(--cyan)}
.cross-passport{font-family:ui-monospace,Menlo,monospace;font-size:13px;font-weight:600;color:var(--text-3);padding:2px 8px;border-radius:6px;background:var(--surface-2);cursor:pointer;transition:color 0.15s,background 0.15s}
.cross-passport:hover{color:var(--cyan);background:var(--cyan-dim)}
.cross-badge{margin-left:auto;font-size:11px;font-weight:600;color:var(--text-4)}
.tbl-wrap{overflow-x:auto;border:1px solid var(--border);border-radius:10px;background:var(--bg)}
.tbl{width:100%;border-collapse:collapse;font-size:13px}
.tbl th,.tbl td{padding:10px 14px;text-align:left;vertical-align:top;border-bottom:1px solid var(--border);word-break:break-word}
.tbl thead th{position:sticky;top:0;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--text-4);background:var(--bg-card);border-bottom:1px solid var(--border);white-space:nowrap}
.tbl tbody tr:hover td{background:var(--surface)}
.tbl td{color:var(--text-2);cursor:pointer}
.trip-col-flag{width:36px;padding-right:0!important}
.trip-col-flag img{width:26px;height:auto;border-radius:3px;display:block;box-shadow:0 0 0 1px rgba(0,0,0,0.15)}
.trip-country{font-weight:700;color:var(--text)}
.trip-date{font-weight:600;color:var(--text-2)}
.trip-arrow{color:var(--text-5);margin:0 2px}
@media(max-width:1100px){.record-grid{grid-template-columns:1fr}}
@media(max-width:768px){.content{padding:20px 16px 70px}.record-grid{grid-template-columns:1fr}.rk{width:120px;font-size:11px}.rv{font-size:13px}.record-row{padding:8px 14px}.source-name{font-size:17px}.profile-grid{grid-template-columns:1fr 1fr}.card-body{padding:4px 16px 18px}}
@media(max-width:480px){.profile-grid{grid-template-columns:1fr}.rk{width:100px}.content{padding:16px 10px 60px}}
@media print{.topbar,.back-top,.toast{display:none!important}.content{padding:0!important}.card,.record-card,.source-group,.request-card{box-shadow:none!important;transform:none!important;background:#FFFFFF!important;border:1px solid #D4D4D8!important;break-inside:auto;page-break-inside:auto}.card-head,.source-head{break-after:avoid}.source-group.collapsed .source-body{display:block!important}.card.collapsed .card-body{display:block!important}}
"""

    @staticmethod
    def _get_scripts() -> str:
        return """
document.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('.card-head, .source-head').forEach(function(head) {
    head.addEventListener('click', function(e) {
      var parent = this.closest('.card, .source-group');
      if (parent) {
        parent.classList.toggle('collapsed');
      }
    });
  });

  document.querySelectorAll('.profile-value, .record-row, .addr-item, .pn-chip, .social-name, .social-sub, .social-detail-val, .cross-fio, .cross-passport, .tbl td').forEach(function(el) {
    el.addEventListener('click', function(e) {
      if (window.getSelection().toString()) return;
      var text = this.textContent.trim();
      if (!text) return;
      copyToClipboard(text, this);
    });
  });

  document.getElementById('requestQueryText').addEventListener('click', function() {
    var text = this.textContent.trim();
    copyToClipboard(text, this);
  });

  function copyToClipboard(text, el) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function() {
        showFeedback(el);
      }).catch(function() {
        fallbackCopy(text, el);
      });
    } else {
      fallbackCopy(text, el);
    }
  }

  function fallbackCopy(text, el) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.cssText = 'position:fixed;opacity:0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch(e) {}
    document.body.removeChild(ta);
    showFeedback(el);
  }

  function showFeedback(el) {
    el.classList.add('copied');
    setTimeout(function() { el.classList.remove('copied'); }, 1200);
  }
});
"""

    @staticmethod
    def _render_profile(profile: List[Dict], profile_all: List[Dict]) -> str:
        if not profile:
            return ""
        total_src = max(1, len(profile))
        html = '<div class="card" id="profile-card"><div class="card-head"><span class="card-chev">▼</span><span class="card-title">Общая сводка</span><span class="card-count">' + str(len(profile)) + '</span></div><div class="card-body"><div class="profile-grid">'
        for f in profile:
            total = f.get('total_sources', total_src)
            count = f.get('count', 1)
            ticks = ''.join(['<span class="conf-tick' + (' on' if i < count else '') + '"></span>' for i in range(total)])
            display = f.get('value', '')
            html += '<div class="profile-field"><span class="profile-label">' + f.get('field', '') + '</span><span class="profile-value">' + display + '</span><div class="confidence-ticks">' + ticks + '<span class="conf-num">' + str(count) + '/' + str(total) + '</span></div></div>'
        html += '</div>'
        if profile_all:
            html += '<div class="profile-subgroup"><div class="profile-subgroup-title">Все найденные значения</div>'
            for grp in profile_all:
                html += '<div class="profile-subgroup-field"><div class="profile-subgroup-head"><span class="profile-label">' + grp.get('field', '') + '</span></div><div class="profile-values-list">'
                for v in grp.get('values', []):
                    display = v.get('value', '')
                    html += '<div class="profile-value-item"><span class="pv-text">' + display + '</span><span class="pv-count">×' + str(v.get('count', 1)) + '</span></div>'
                html += '</div></div>'
            html += '</div>'
        html += '</div></div>'
        return html

    @staticmethod
    def _render_phonebook(names: List[str]) -> str:
        if not names:
            return ""
        clean = [n for n in names if ReportGenerator._is_valid_name(n)]
        noise = [n for n in names if not ReportGenerator._is_valid_name(n)]
        html = '<div class="card" id="phonebook-card"><div class="card-head"><span class="card-chev">▼</span><span class="card-title">Возможные имена</span><span class="card-count">' + str(len(clean)) + '</span></div><div class="card-body"><div class="pn-chips">'
        for n in clean[:50]:
            html += '<span class="pn-chip">' + n + '</span>'
        html += '</div>'
        if noise:
            html += '<div class="pn-noise-section"><div class="pn-noise-title">Сокращения / прочее (' + str(len(noise)) + ')</div><div class="pn-chips">'
            for n in noise[:20]:
                html += '<span class="pn-chip">' + n + '</span>'
            html += '</div></div>'
        html += '</div></div>'
        return html

    @staticmethod
    def _render_social_profiles(profiles: List[Dict]) -> str:
        if not profiles:
            return ""
        html = '<div class="card" id="social-card"><div class="card-head"><span class="card-chev">▼</span><span class="card-title">Профили</span><span class="card-count">' + str(len(profiles)) + '</span></div><div class="card-body"><div class="social-grid">'
        for p in profiles[:20]:
            display = p.get('display', '') or p.get('name', '')
            label = p.get('label', p.get('network', '').upper())
            link = p.get('link', '')
            html += '<div class="social-card-mini"><div class="social-card-head"><span class="social-avatar social-avatar-ico">👤</span><div class="social-meta"><div class="social-net"><span class="social-net-label">' + label + '</span></div>'
            if display:
                html += '<div class="social-name">' + display + '</div>'
            html += '</div>'
            if link:
                html += '<a class="social-open" href="' + link + '" target="_blank" rel="noopener">↗</a>'
            html += '</div></div>'
        html += '</div></div></div>'
        return html

    @staticmethod
    def _render_banks(banks: List[Dict]) -> str:
        if not banks:
            return ""
        html = '<div class="card" id="banks-card"><div class="card-head"><span class="card-chev">▼</span><span class="card-title">Банки</span><span class="card-count">' + str(len(banks)) + '</span></div><div class="card-body"><div class="social-grid">'
        for b in banks[:20]:
            label = b.get('label', 'Банк')
            display = b.get('display', '')
            html += '<div class="social-card-mini"><div class="social-card-head"><span class="social-avatar bank-avatar-letter">' + (label[0] if label else 'B') + '</span><div class="social-meta"><div class="social-net"><span class="social-net-label">' + label + '</span></div>'
            if display:
                html += '<div class="social-name">' + display + '</div>'
            html += '</div></div></div>'
        html += '</div></div></div>'
        return html

    @staticmethod
    def _render_addresses(addresses: List[Dict]) -> str:
        if not addresses:
            return ""
        html = '<div class="card" id="addresses-card"><div class="card-head"><span class="card-chev">▼</span><span class="card-title">Адреса</span><span class="card-count">' + str(len(addresses)) + '</span></div><div class="card-body"><div class="addr-list">'
        for a in addresses[:30]:
            value = a.get('value', '')
            key = a.get('key', '')
            count = a.get('count', 1)
            src = a.get('source', '')
            html += '<div class="addr-group"><div class="addr-group-items"><div class="addr-item"><div class="addr-row"><span class="addr-link">' + value + '</span><span class="addr-count">×' + str(count) + '</span></div><div class="addr-meta">' + key + ' — ' + src + '</div></div></div></div>'
        html += '</div></div></div>'
        return html

    @staticmethod
    def _render_crossings(crossings: List[Dict]) -> str:
        if not crossings:
            return ""
        html = '<div class="card" id="crossings-card"><div class="card-head"><span class="card-chev">▼</span><span class="card-title">Пересечения границы</span><span class="card-count">' + str(len(crossings)) + '</span></div><div class="card-body">'
        for grp in crossings[:10]:
            fio = grp.get('fio', '')
            passport = grp.get('passport', '')
            rows = grp.get('rows', [])
            html += '<div class="cross-group"><div class="cross-group-title"><span class="cross-fio">' + fio + '</span><span class="cross-passport">' + passport + '</span><span class="cross-badge">' + str(len(rows)) + ' поездок</span></div><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Дата</th><th>Откуда</th><th>Куда</th><th>Информация</th></tr></thead><tbody>'
            for r in rows[:10]:
                data = r.get('data', {})
                date = data.get('Дата пересечения границы', '')
                from_place = data.get('Страна отправления', '') + ' ' + data.get('Город отправления', '')
                to_place = data.get('Страна прибытия', '') + ' ' + data.get('Город прибытия', '')
                info = data.get('Номер рейса', '') or data.get('Гос номер', '')
                html += '<tr><td>' + date + '</td><td>' + from_place + '</td><td>' + to_place + '</td><td>' + info + '</td></tr>'
            html += '</tbody></table></div></div>'
        html += '</div></div>'
        return html

    @staticmethod
    def _render_sources(groups: Dict) -> str:
        if not groups:
            return ""
        html = ''
        for name, g in groups.items():
            records = g.get('records', [])
            if not records:
                continue
            html += '<div class="source-group" id="src-' + str(hash(name)) + '"><div class="source-head"><span class="source-chevron">▼</span><span class="source-name">' + name + '</span><span class="source-count">' + str(len(records)) + '</span></div><div class="source-body"><div class="record-grid">'
            for rec in records[:50]:
                html += '<div class="record-card">'
                for key, value in rec.items():
                    if value is None or value == '':
                        continue
                    html += '<div class="record-row"><span class="rk">' + key + '</span><span class="rv">' + str(value) + '</span></div>'
                html += '</div>'
            html += '</div></div></div>'
        return html

    @staticmethod
    def _render_coverage(stats: Dict) -> str:
        cats = [
            {'key': 'profile', 'label': 'Профиль', 'count': stats.get('profile_count', 0)},
            {'key': 'addresses', 'label': 'Адреса', 'count': stats.get('addresses_count', 0)},
            {'key': 'social', 'label': 'Соцсети', 'count': stats.get('social_count', 0)},
            {'key': 'banks', 'label': 'Банки', 'count': stats.get('banks_count', 0)},
            {'key': 'docs', 'label': 'Документы', 'count': stats.get('docs_count', 0)},
            {'key': 'work', 'label': 'Работа', 'count': stats.get('work_count', 0)},
            {'key': 'connections', 'label': 'Связи', 'count': stats.get('connections_count', 0)},
            {'key': 'auto', 'label': 'Авто', 'count': stats.get('auto_count', 0)},
        ]
        filled = sum(1 for c in cats if c['count'] > 0)
        total = len(cats)
        pct = round((filled / total) * 100) if total else 0
        html = '<div class="card" id="coverage-card"><div class="card-head"><span class="card-chev">▼</span><span class="card-title">Покрытие отчёта</span><span class="card-count">' + str(filled) + '/' + str(total) + '</span><span class="cov-pct">' + str(pct) + '%</span></div><div class="card-body"><div class="cov-grid">'
        for c in cats:
            ok = c['count'] > 0
            html += '<div class="cov-tile ' + ('ok' if ok else 'empty') + '"><span class="cov-mark">' + ('✓' if ok else '✗') + '</span><span class="cov-name">' + c['label'] + '</span>' + (('<span class="cov-num">' + str(c['count']) + '</span>') if ok else '') + '</div>'
        html += '</div></div></div>'
        return html

    @staticmethod
    def _calculate_stats(data: Dict) -> Dict:
        return {
            'profile_count': len(data.get('profile', [])),
            'addresses_count': len(data.get('addresses', [])),
            'social_count': len(data.get('social_profiles', [])),
            'banks_count': len(data.get('banks', [])),
            'docs_count': len(data.get('documents', [])) if 'documents' in data else 0,
            'work_count': len(data.get('work', [])) if 'work' in data else 0,
            'connections_count': len(data.get('connections', [])) if 'connections' in data else 0,
            'auto_count': len(data.get('vehicles', [])) if 'vehicles' in data else 0,
        }

    @staticmethod
    def _is_valid_name(s: str) -> bool:
        if not s or len(s) < 3:
            return False
        letters = sum(1 for c in s if c.isalpha())
        if letters < 3:
            return False
        if s.isdigit() or len(s) <= 4 and letters < 3:
            return False
        return True


def generate_html_report(data: Dict[str, Any]) -> str:
    return ReportGenerator.generate_html_report(data)


# ==================== keyboards.py ====================
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Поиск", callback_data="menu_search")],
        [InlineKeyboardButton(text="👤 Профиль", callback_data="menu_profile")],
        [InlineKeyboardButton(text="💰 Прайс", callback_data="menu_pricing")],
        [InlineKeyboardButton(text="🎟️ Активация", callback_data="menu_activation")]
    ])

def get_search_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Стандартный поиск", callback_data="search_standard")],
        [InlineKeyboardButton(text="💎 Премиум поиск", callback_data="search_premium")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
    ])

def get_admin_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users")],
        [InlineKeyboardButton(text="🎟️ Промокоды", callback_data="admin_promo")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
    ])