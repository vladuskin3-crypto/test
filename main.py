import telebot
from telebot import types

# ================= НАСТРОЙКИ =================
# ⚠️ ВСТАВЬ СЮДА НОВЫЙ ТОКЕН (старый обязательно отзови в BotFather!)
TOKEN = '8978072024:AAGoedcdYdpzNUB4e-MB3ObLCpY2oaPtSjs'

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user = message.from_user
    
    # Приветственный текст
    text = (
        f"👋 Привет, {user.first_name}! Добро пожаловать в сервис сделок.\n\n"
        "Здесь ты можешь безопасно создавать сделки, следить за балансом и управлять своими операциями."
    )
    
    # Создаем клавиатуру (Inline - кнопки под сообщением)
    markup = types.InlineKeyboardMarkup(row_width=2) # row_width=2 значит по 2 кнопки в ряд
    
    # Формируем кнопки
    # Используем callback_data для внутренней логики бота
    btn_deal = types.InlineKeyboardButton("💼 Создать сделку", callback_data="action_create_deal")
    btn_funds = types.InlineKeyboardButton("💰 Средства", callback_data="action_funds")
    btn_my_deals = types.InlineKeyboardButton("📋 Мои сделки", callback_data="action_my_deals")
    btn_requisites = types.InlineKeyboardButton("🏦 Реквизиты", callback_data="action_requisites")
    btn_lang = types.InlineKeyboardButton("🌐 Язык", callback_data="action_lang")
    btn_support = types.InlineKeyboardButton("💬 Поддержка", callback_data="action_support")
    btn_verify = types.InlineKeyboardButton("✅ Верификация", callback_data="action_verify")
    btn_ref = types.InlineKeyboardButton("👥 Рефералы", callback_data="action_ref")
    btn_about = types.InlineKeyboardButton("ℹ️ О сервисе", callback_data="action_about")

    # Добавляем кнопки на сетку (по 2 в ряд)
    markup.add(btn_deal, btn_funds)
    markup.add(btn_my_deals, btn_requisites)
    markup.add(btn_lang, btn_support)
    markup.add(btn_verify, btn_ref)
    markup.add(btn_about) # Последняя кнопка одна в ряду
    
    bot.send_message(
        message.chat.id, 
        text, 
        reply_markup=markup
    )

# --- Обработчики нажатий (Заглушки) ---
# Здесь будет логика каждой кнопки. Пока они просто отвечают текстом.

@bot.callback_query_handler(func=lambda call: call.data == "action_create_deal")
def cb_create_deal(call):
    bot.answer_callback_query(call.id, "Открываем форму создания сделки...")
    bot.send_message(call.message.chat.id, "📝 **Создание сделки**\nСкоро здесь появится форма для ввода суммы и условий.", parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data == "action_funds")
def cb_funds(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "💰 **Баланс:** 0.00 ₽\n\nЗдесь будет история пополнений и списаний.")

@bot.callback_query_handler(func=lambda call: call.data == "action_my_deals")
def cb_my_deals(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "📋 **Мои сделки**\nАктивных сделок: 0\nЗавершенных: 0")

@bot.callback_query_handler(func=lambda call: call.data == "action_requisites")
def cb_requisites(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "🏦 **Реквизиты для оплаты**\n\nBTC: `bc1q...`\nUSDT (TRC20): `T...`\n\n_Скопируй адрес внимательно!_", parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data == "action_lang")
def cb_lang(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "🌐 **Выбор языка**\n🇷🇺 Русский (текущий)\n🇬🇧 English")

@bot.callback_query_handler(func=lambda call: call.data == "action_support")
def cb_support(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "💬 **Поддержка**\nНапиши свой вопрос сюда, и оператор ответит в ближайшее время.")

@bot.callback_query_handler(func=lambda call: call.data == "action_verify")
def cb_verify(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "✅ **Верификация**\nЗагрузи фото паспорта и селфи для подтверждения личности.")

@bot.callback_query_handler(func=lambda call: call.data == "action_ref")
def cb_ref(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, f"👥 **Рефералы**\nТвоя ссылка: `t.me/YourBot?start=ref_{call.from_user.id}`", parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data == "action_about")
def cb_about(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "ℹ️ **О сервисе**\nМы помогаем проводить безопасные сделки между пользователями. Гарантия возврата средств при спорах.")

# Запуск бота
if __name__ == '__main__':
    print("Бот запущен...")
    try:
        bot.polling(none_stop=True, interval=0)
    except Exception as e:
        print(f"Ошибка: {e}")
