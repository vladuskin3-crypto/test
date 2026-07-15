import telebot
from telebot import types
import datetime

# ================= НАСТРОЙКИ =================
# ⚠️ ВСТАВЬ СЮДА НОВЫЙ ТОКЕН (старый обязательно отзови в BotFather!)
TOKEN = '8978072024:AAGoedcdYdpzNUB4e-MB3ObLCpY2oaPtSjs'

# ID Админа (куда кидать заявки на верификацию и поддержку). Узнай у @userinfobot
ADMIN_ID = 7885156097 

bot = telebot.TeleBot(TOKEN)

# Имитация базы данных (в памяти, при перезапуске сбросится. Для прода нужен SQLite)
# Структура: { user_id: { deals_count, verified, balance, ... } }
user_data = {}

def get_user_stats(user_id):
    """Получает или создает статистику пользователя"""
    if str(user_id) not in user_data:
        user_data[str(user_id)] = {
            'deals_count': 0,
            'successful_deals': 0,
            'total_volume': 0.0,
            'verified': False,
            'ref_invites': 0,
            'balance': 0.0
        }
    return user_data[str(user_id)]

# ================= ГЛАВНОЕ МЕНЮ =================
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user = message.from_user
    stats = get_user_stats(user.id)
    
    text = (
        f"👋 Привет, {user.first_name}! Добро пожаловать в сервис сделок.\n\n"
        "Выбери действие в меню ниже:"
    )
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    # Кнопки главного меню
    btn_deal = types.InlineKeyboardButton("💼 Создать сделку", callback_data="main_create_deal")
    btn_funds = types.InlineKeyboardButton("💰 Средства", callback_data="main_funds")
    btn_my_deals = types.InlineKeyboardButton("📋 Мои сделки", callback_data="main_my_deals")
    btn_requisites = types.InlineKeyboardButton("🏦 Реквизиты", callback_data="main_requisites")
    btn_lang = types.InlineKeyboardButton("🌐 Язык", callback_data="main_lang")
    btn_support = types.InlineKeyboardButton("💬 Поддержка", callback_data="main_support")
    btn_verify = types.InlineKeyboardButton("✅ Верификация", callback_data="main_verify")
    btn_ref = types.InlineKeyboardButton("👥 Рефералы", callback_data="main_ref")
    btn_about = types.InlineKeyboardButton("ℹ️ О сервисе", callback_data="main_about")

    markup.add(btn_deal, btn_funds)
    markup.add(btn_my_deals, btn_requisites)
    markup.add(btn_lang, btn_support)
    markup.add(btn_verify, btn_ref)
    markup.add(btn_about)
    
    bot.send_message(message.chat.id, text, reply_markup=markup)

# ================= 1. СОЗДАТЬ СДЕЛКУ =================
@bot.callback_query_handler(func=lambda call: call.data == "main_create_deal")
def cb_create_deal_menu(call):
    text = "Выберите вашу роль в сделке:"
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("🧑‍💼 Я продавец", callback_data="role_seller"),
        types.InlineKeyboardButton("🛒 Я покупатель", callback_data="role_buyer")
    )
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
    
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data in ["role_seller", "role_buyer"])
def cb_role_selected(call):
    role = "Продавец" if call.data == "role_seller" else "Покупатель"
    text = f"✅ Вы выбрали роль: <b>{role}</b>.\n\nЗдесь будет форма создания сделки (выбор товара, сумма, условия).\n(Функционал в разработке)"
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)


# ================= 2. СРЕДСТВА =================
@bot.callback_query_handler(func=lambda call: call.data == "main_funds")
def cb_funds_menu(call):
    stats = get_user_stats(call.from_user.id)
    text = (
        f"💰 <b>Средства</b>\n\n"
        f"Текущий баланс: <b>{stats['balance']} ₽</b>\n\n"
        "Выберите действие:"
    )
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("➕ Пополнить", callback_data="funds_topup"),
        types.InlineKeyboardButton("➖ Вывести", callback_data="funds_withdraw")
    )
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
    
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data in ["funds_topup", "funds_withdraw"])
def cb_funds_action(call):
    action = "пополнения" if call.data == "funds_topup" else "вывода"
    text = f"⚠️ <b>Раздел {action} в разработке</b>.\n\nВ реальном проекте здесь была бы интеграция с платежными шлюзами (YooKassa, CryptoBot и т.д.)."
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="main_funds"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)


# ================= 3. МОИ СДЕЛКИ =================
@bot.callback_query_handler(func=lambda call: call.data == "main_my_deals")
def cb_my_deals(call):
    stats = get_user_stats(call.from_user.id)
    
    if stats['deals_count'] == 0:
        text = "📭 <b>Мои сделки</b>\n\nУ вас пока нет сделок."
    else:
        text = (
            f"📊 <b>Статистика ваших сделок</b>\n\n"
            f"Всего сделок: {stats['deals_count']}\n"
            f"Успешных: {stats['successful_deals']}\n"
            f"Общий объем: {stats['total_volume']} ₽"
        )
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
    
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)


# ================= 4. РЕКВИЗИТЫ =================
@bot.callback_query_handler(func=lambda call: call.data == "main_requisites")
def cb_requisites_menu(call):
    text = "Выберите тип реквизитов:"
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("💳 Карта", callback_data="req_card"),
        types.InlineKeyboardButton("⚡ Крипта", callback_data="req_crypto")
    )
    markup.add(
        types.InlineKeyboardButton("⭐ Stars", callback_data="req_stars"),
        types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")
    )
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("req_"))
def cb_req_type(call):
    req_map = {
        "req_card": "💳 Реквизиты карты: 5536 9137 ... (пример)",
        "req_crypto": "⚡ BTC: bc1q... | USDT: T...",
        "req_stars": "⭐ Telegram Stars: Доступно в настройках профиля."
    }
    text = req_map.get(call.data, "Реквизиты не найдены")
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="main_requisites"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)


# ================= 5. ЯЗЫК =================
@bot.callback_query_handler(func=lambda call: call.data == "main_lang")
def cb_lang_menu(call):
    text = "Выберите язык:"
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
        types.InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")
    )
    markup.add(
        types.InlineKeyboardButton("🇨🇳 Китайский", callback_data="lang_cn"),
        types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")
    )
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("lang_"))
def cb_lang_selected(call):
    lang_names = {"lang_ru": "Русский", "lang_en": "English", "lang_cn": "Китайский"}
    selected = lang_names.get(call.data, "Неизвестный")
    text = f"🌐 Язык изменен на: <b>{selected}</b>.\n(В этом примере язык меняется только визуально для сообщения)"
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="main_lang"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)


# ================= 6. ПОДДЕРЖКА =================
@bot.callback_query_handler(func=lambda call: call.data == "main_support")
def cb_support(call):
    # Ссылка на админа или канал поддержки
    support_link = f"https://t.me/{ADMIN_ID}" # Или юзернейм поддержки
    text = (
        "💬 <b>Поддержка</b>\n\n"
        "Если у вас возникли вопросы, нажмите кнопку ниже, чтобы связаться с оператором."
    )
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Написать оператору", url=support_link))
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)


# ================= 7. ВЕРИФИКАЦИЯ =================
@bot.callback_query_handler(func=lambda call: call.data == "main_verify")
def cb_verify_info(call):
    stats = get_user_stats(call.from_user.id)
    
    # Логика проверки условий (30 сделок, оборот 1500)
    is_eligible = stats['successful_deals'] >= 30 and stats['total_volume'] >= 1500
    
    status_text = "✅ Вы соответствуете требованиям для подачи заявки!" if is_eligible else "❌ У вас недостаточно сделок или оборота для верификации."
    
    text = (
        f"🆔 <b>Верификация</b>\n\n"
        f"{status_text}\n\n"
        "Требования:\n"
        "• 30+ успешных сделок\n"
        "• Оборот от 1,500 ₽\n\n"
        "Преимущества:\n"
        "• Автовывод средств\n"
        "• Кредитная поддержка\n"
        "• Ускоренное решение споров\n\n"
        "Подайте заявку, и администрация рассмотрит её."
    )
    
    markup = types.InlineKeyboardMarkup()
    if is_eligible:
        markup.add(types.InlineKeyboardButton("🚀 Подать заявку", callback_data="verify_submit"))
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
    
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "verify_submit")
def cb_verify_submit(call):
    # Отправляем уведомление админу
    try:
        bot.send_message(
            ADMIN_ID, 
            f"⚠️ <b>НОВАЯ ЗАЯВКА НА ВЕРИФИКАЦИЮ!</b>\n"
            f"Пользователь: @{call.from_user.username} ({call.from_user.id})\n"
            f"Статус: Ожидает проверки",
            parse_mode="HTML"
        )
    except:
        pass
        
    text = "✅ Ваша заявка отправлена администрации. Ожидайте ответа в ближайшее время."
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="main_verify"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)


# ================= 8. РЕФЕРАЛЫ =================
@bot.callback_query_handler(func=lambda call: call.data == "main_ref")
def cb_ref(call):
    stats = get_user_stats(call.from_user.id)
    ref_link = f"t.me/YourBotName?start=ref_{call.from_user.id}" # ЗАМЕНИ YourBotName на имя своего бота
    
    text = (
        f"👥 <b>Реферальная программа</b>\n\n"
        f"Ваша ссылка: <code>{ref_link}</code>\n"
        f"Приглашено пользователей: {stats['ref_invites']}\n\n"
        "За активных приглашенных пользователей начисляются бонусы."
    )
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)


# ================= 9. О СЕРВИСЕ =================
@bot.callback_query_handler(func=lambda call: call.data == "main_about")
def

# Запуск бота
if __name__ == '__main__':
    print("Бот запущен...")
    try:
        bot.polling(none_stop=True, interval=0)
    except Exception as e:
        print(f"Ошибка: {e}")
