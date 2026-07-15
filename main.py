import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ================= НАСТРОЙКИ =================
API_TOKEN = '8980419841:AAEHsZTfX91LfU7f6V63bbE11Bw6iCK8mm4'  # <-- Вставь сюда токен от BotFather
CHANNEL_URL = "https://t.me/WhiHosting'"  # <-- Ссылка на твой ТГК
SUPPORT_BOT = "t.me/suportWhiteHosting"  # <-- Юзернейм бота поддержки

# Включаем логирование, чтобы видеть ошибки в консоли
logging.basicConfig(level=logging.INFO)

# Инициализация бота и диспетчера
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# ================= БАЗА ДАННЫХ (В ПАМЯТИ) =================
# В реальном проекте это была бы SQL база данных. Здесь храним для примера.
# Формат: { username: status, likes, dislikes, reports }
database = {
    "scam_user_1": {"status": "red", "likes": 0, "dislikes": 5, "reports": []},
    "good_user_1": {"status": "green", "likes": 10, "dislikes": 0, "reports": []}
}

# Хранилище состояний (кто что сейчас делает)
user_states = {} 

# ================= КЛАВИАТУРЫ =================

def get_main_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="🔍 Поиск", callback_data="search_start")
    builder.button(text="⚠️ Подать жалобу", callback_data="report_start")
    builder.button(text="👤 Профиль", callback_data="profile_show")
    builder.button(text="📢 Наш ТГК", url=CHANNEL_URL)
    builder.button(text="🆘 Поддержка", url=SUPPORT_BOT)
    builder.adjust(2, 2, 1) # Расположение кнопок
    return builder.as_markup()

def get_search_result_keyboard(target_username):
    builder = InlineKeyboardBuilder()
    builder.button(text="👍 Лайкнуть", callback_data=f"like_{target_username}")
    builder.button(text="👎 Дизлайкнуть", callback_data=f"dislike_{target_username}")
    builder.button(text="🔙 Назад", callback_data="main_menu")
    return builder.as_markup()

# ================= ОБРАБОТЧИКИ (HANDLERS) =================

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    text = (
        "Приветствую тебя! Ты попал в белую скам базу. "
        "Тут ты сможешь проверить людей: заметен ли он на скам и всякое такое. "
        "Можешь отправить жалобу на другого человека с доказательствами. "
        "Удачи тебе, дружище!"
    )
    await message.answer(text, reply_markup=get_main_menu())

@dp.callback_query(F.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "Главное меню:",
        reply_markup=get_main_menu()
    )

# --- ЛОГИКА ПОИСКА ---
@dp.callback_query(F.data == "search_start")
async def start_search(callback: types.CallbackQuery):
    await callback.message.edit_text("🔍 Напиши юзернейм человека (без @), которого хочешь проверить:")
    user_states[callback.from_user.id] = "waiting_for_search"

@dp.message(F.text)
async def process_search(message: types.Message):
    user_id = message.from_user.id
    if user_states.get(user_id) != "waiting_for_search":
        return # Игнорируем, если не ждали поиска

    target_username = message.text.strip().lower()
    
    # Убираем @ если пользователь его ввел
    if target_username.startswith('@'):
        target_username = target_username[1:]

    if target_username in database:
        data = database[target_username]
        status_emoji = "🔴" if data['status'] == 'red' else "🟢"
        status_text = "Скам" if data['status'] == 'red' else "Не скам"
        
        # Пытаемся получить аватарку (упрощенно, берем первую фото профиля)
        # Примечание: aiogram не умеет легко скачивать аватарки без доп. запросов к API.
        # Для демо выведем текст.
        
        result_text = (
            f"👤 **Профиль:** @{target_username}\n"
            f"💼 **Статус:** {status_emoji} {status_text}\n"
            f"👍 Лайки: {data['likes']}\n"
            f"👎 Дизлайки: {data['dislikes']}"
        )
        await message.answer(result_text, parse_mode="Markdown", reply_markup=get_search_result_keyboard(target_username))
    else:
        await message.answer("❌ Пользователь не найден в базе. Попробуй другого или подай жалобу, чтобы добавить его.")
    
    user_states[user_id] = None

@dp.callback_query(F.data.startswith("like_"))
async def like_user(callback: types.CallbackQuery):
    username = callback.data.split("_")[1]
    if username in database:
        database[username]['likes'] += 1
        await callback.answer(f"👍 Поставлен лайк пользователю @{username}")
        # Обновляем сообщение (опционально)
    else:
        await callback.answer("Пользователь не найден")

@dp.callback_query(F.data.startswith("dislike_"))
async def dislike_user(callback: types.CallbackQuery):
    username = callback.data.split("_")[1]
    if username in database:
        database[username]['dislikes'] += 1
        if database[username]['dislikes'] >= 5:
            database[username]['status'] = 'red' # Автоматически помечаем как скам при 5 дизлайках
        await callback.answer(f"👎 Поставлен дизлайк пользователю @{username}")
    else:
        await callback.answer("Пользователь не найден")

# --- ЛОГИКА ЖАЛОБЫ ---
@dp.callback_query(F.data == "report_start")
async def start_report(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "⚠️ **Подача жалобы**\n\n"
        "1. Напиши юзернейм нарушителя (без @).\n"
        "2. В следующем сообщении опиши, в чем обман.\n"
        "3. Прикрепи фото/скриншоты как доказательства."
    )
    user_states[callback.from_user.id] = "waiting_report_user"

@dp.message(F.text)
async def process_report_step1(message: types.Message):
    user_id = message.from_user.id
    state = user_states.get(user_id)

    if state == "waiting_report_user":
        target = message.text.strip()
        if target.startswith('@'): target = target[1:]
        user_states[user_id] = {"step": "waiting_desc", "target": target}
        await message.answer(f"📝 Пользователь: @{target}. Теперь напиши, в чем суть обмана:")
    
    elif isinstance(state, dict) and state.get("step") == "waiting_desc":
        desc = message.text
        user_states[user_id]["desc"] = desc
        await message.answer("📎 Отлично! Теперь прикрепи фото или скриншот с доказательствами:")
        user_states[user_id]["step"] = "waiting_photo"

@dp.message(F.photo)
async def process_report_photo(message: types.Message):
    user_id = message.from_user.id
    state = user_states.get(user_id)

    if isinstance(state, dict) and state.get("step") == "waiting_photo":
        photo_id = message.photo[-1].file_id
        target = state["target"]
        desc = state["desc"]
        reporter = message.from_user.username or str(message.from_user.id)
        
        # Сохраняем жалобу (в реальном проекте тут INSERT в SQL)
        if target not in database:
            database[target] = {"status": "unknown", "likes": 0, "dislikes": 0, "reports": []}
        
        database[target]["reports"].append({
            "reporter": reporter,
            "description": desc,
            "photo_id": photo_id
        })
        
        await message.answer("✅ Жалоба успешно отправлена администраторам! Спасибо за помощь в очистке базы.")
        user_states[user_id] = None
    else:
        # Если прислали фото не в процессе жалобы
        pass 

# --- ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ ---
@dp.callback_query(F.data == "profile_show")
async def show_profile(callback: types.CallbackQuery):
    user = callback.from_user
    username = user.username or "Нет юзернейма"
    
    # В этой простой версии у всех пользователей статус "зеленый", 
    # так как мы не храним статусы пользователей, только проверяемых.
    status_text = "🟢 Не скам (Ваш статус)" 
    
    text = (
        f"👤 **Твой профиль**\n\n"
        f"🆔 ID: `{user.id}`\n"
        f"👤 Юзернейм: @{username}\n"
        f"💼 Статус: {status_text}"
    )
    await callback.message.edit_text(text, parse_mode="Markdown")

# ================= ЗАПУСК =================
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
