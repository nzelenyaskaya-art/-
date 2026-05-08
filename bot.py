# ============================
# TELEGRAM БОТ ДЛЯ ПРОДАЖИ РЕКЛАМЫ
# Библиотека: pyTelegramBotAPI
# Один файл — полный рабочий код
# ============================
#
# КАК ЗАПУСТИТЬ:
# 1. pip install pyTelegramBotAPI
# 2. Вставь токен в BOT_TOKEN (получи у @BotFather)
# 3. Вставь свой ID в ADMIN_ID (узнай у @userinfobot)
# 4. python bot.py
# ============================

import telebot
import json
import os
import logging
from datetime import datetime
from telebot.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    LabeledPrice,
    ShippingOption
)

# ============================
# НАСТРОЙКИ — ВСТАВЬ СВОИ ДАННЫЕ
# ============================

BOT_TOKEN = "8334592557:AAGm40G2XVelE987Q60RHDQ2WGvHvLsEEec"  # <- токен от @BotFather
ADMIN_ID  = 5091050041                  # <- твой Telegram ID (@userinfobot)

# Создаём бота
bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

# ============================
# ТАРИФНЫЕ ПЛАНЫ
# ============================

AD_PLANS = {
    "1day": {
        "title":         "📅 Реклама на 1 день",
        "description":   "Ваша реклама будет размещена на 1 день в нашем канале.",
        "duration_days": 1,
        "price_stars":   50,
        "emoji":         "🥉",
    },
    "3days": {
        "title":         "📅 Реклама на 3 дня",
        "description":   "Ваша реклама будет размещена на 3 дня в нашем канале.",
        "duration_days": 3,
        "price_stars":   120,
        "emoji":         "🥈",
    },
    "7days": {
        "title":         "📅 Реклама на 7 дней",
        "description":   "Ваша реклама будет размещена на 7 дней в нашем канале.",
        "duration_days": 7,
        "price_stars":   250,
        "emoji":         "🥇",
    },
}

# ============================
# БАЗА ДАННЫХ (JSON-файл)
# ============================

DB_FILE = "purchases.json"

def db_load():
    """Загружает покупки из файла"""
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def db_save_purchase(user_id, username, first_name, plan_id):
    """Сохраняет покупку в файл"""
    plan     = AD_PLANS[plan_id]
    data     = db_load()
    purchase = {
        "user_id":       user_id,
        "username":      username or "—",
        "first_name":    first_name or "—",
        "plan_id":       plan_id,
        "plan_title":    plan["title"],
        "price_stars":   plan["price_stars"],
        "duration_days": plan["duration_days"],
        "date":          datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    data.append(purchase)
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return purchase

def db_get_user_purchases(user_id):
    """Возвращает все покупки пользователя"""
    return [p for p in db_load() if p["user_id"] == user_id]

# ============================
# INLINE-КЛАВИАТУРЫ (кнопки)
# ============================

def kb_main_menu():
    """Главное меню"""
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🛒 Купить рекламу",  callback_data="buy_menu"))
    kb.add(InlineKeyboardButton("📋 Мои покупки",     callback_data="my_purchases"))
    kb.add(InlineKeyboardButton("ℹ️ Помощь",          callback_data="help"))
    return kb

def kb_plans():
    """Меню выбора тарифа"""
    kb = InlineKeyboardMarkup()
    for plan_id, plan in AD_PLANS.items():
        label = f"{plan['emoji']} {plan['duration_days']} дн. — ⭐ {plan['price_stars']} Stars"
        kb.add(InlineKeyboardButton(label, callback_data=f"select_plan:{plan_id}"))
    kb.add(InlineKeyboardButton("◀️ Назад", callback_data="back_to_menu"))
    return kb

def kb_confirm(plan_id):
    """Кнопки подтверждения покупки"""
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("⭐ Оплатить Stars",  callback_data=f"pay:{plan_id}"))
    kb.add(InlineKeyboardButton("◀️ Выбрать другой", callback_data="buy_menu"))
    return kb

def kb_back():
    """Кнопка возврата в главное меню"""
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🏠 Главное меню", callback_data="back_to_menu"))
    return kb

# ============================
# ТЕКСТЫ СООБЩЕНИЙ
# ============================

def text_start(first_name):
    return (
        f"👋 Привет, <b>{first_name}</b>!\n\n"
        "🎯 Я помогу разместить <b>рекламу</b> в нашем канале.\n\n"
        "💳 Оплата через <b>Telegram Stars</b> — быстро и безопасно.\n\n"
        "Выбери действие в меню ниже 👇"
    )

def text_help():
    return (
        "ℹ️ <b>Справка по боту</b>\n\n"
        "<b>Как купить рекламу:</b>\n"
        "1️⃣ Нажми «Купить рекламу»\n"
        "2️⃣ Выбери тарифный план\n"
        "3️⃣ Подтверди и оплати Stars\n"
        "4️⃣ Получи подтверждение 🎉\n\n"
        "<b>Тарифы:</b>\n"
        "🥉 1 день  — ⭐ 50 Stars\n"
        "🥈 3 дня   — ⭐ 120 Stars\n"
        "🥇 7 дней  — ⭐ 250 Stars\n\n"
        "<b>Команды:</b>\n"
        "/start — Главное меню\n"
        "/buy   — Купить рекламу\n"
        "/help  — Эта справка\n\n"
        "❓ Вопросы? Пиши администратору @Larik2011."
    )

def text_plan_info(plan_id):
    p = AD_PLANS[plan_id]
    return (
        f"{p['emoji']} <b>{p['title']}</b>\n\n"
        f"📝 {p['description']}\n\n"
        f"⏱ Срок размещения: <b>{p['duration_days']} дн.</b>\n"
        f"💰 Стоимость: <b>⭐ {p['price_stars']} Stars</b>\n\n"
        "Нажми <b>«Оплатить»</b> для покупки:"
    )

def text_success(plan_id):
    p = AD_PLANS[plan_id]
    return (
        "🎉 <b>Оплата прошла успешно!</b>\n\n"
        f"✅ Тариф: {p['title']}\n"
        f"⏱ Срок: {p['duration_days']} дн.\n"
        f"⭐ Оплачено: {p['price_stars']} Stars\n\n"
        "📩 Администратор свяжется с вами для размещения рекламы.\n\n"
        "Спасибо за покупку! 🙏"
    )

def text_admin_notify(user_id, username, first_name, purchase):
    return (
        "🔔 <b>Новая покупка рекламы!</b>\n\n"
        f"👤 Имя: {first_name}\n"
        f"🔗 Username: @{username}\n"
        f"🆔 ID: <code>{user_id}</code>\n\n"
        f"📌 Тариф: {purchase['plan_title']}\n"
        f"⏱ Срок: {purchase['duration_days']} дн.\n"
        f"⭐ Сумма: {purchase['price_stars']} Stars\n"
        f"📅 Дата: {purchase['date']}"
    )

# ============================
# ОБРАБОТЧИКИ КОМАНД
# ============================

@bot.message_handler(commands=["start"])
def cmd_start(message):
    """Команда /start — приветствие"""
    bot.send_message(
        message.chat.id,
        text_start(message.from_user.first_name),
        reply_markup=kb_main_menu()
    )

@bot.message_handler(commands=["buy"])
def cmd_buy(message):
    """Команда /buy — показать тарифы"""
    bot.send_message(
        message.chat.id,
        "📋 <b>Выберите тарифный план:</b>",
        reply_markup=kb_plans()
    )

@bot.message_handler(commands=["help"])
def cmd_help(message):
    """Команда /help — справка"""
    bot.send_message(
        message.chat.id,
        text_help(),
        reply_markup=kb_back()
    )

# ============================
# ОБРАБОТЧИКИ INLINE-КНОПОК
# ============================

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    """Обрабатывает все нажатия inline-кнопок"""

    # Всегда отвечаем на callback чтобы убрать "часики" на кнопке
    bot.answer_callback_query(call.id)

    data    = call.data
    chat_id = call.message.chat.id
    msg_id  = call.message.message_id
    user    = call.from_user

    # --- Главное меню ---
    if data == "back_to_menu":
        bot.edit_message_text(
            text_start(user.first_name),
            chat_id, msg_id,
            reply_markup=kb_main_menu()
        )

    # --- Меню тарифов ---
    elif data == "buy_menu":
        bot.edit_message_text(
            "📋 <b>Выберите тарифный план:</b>",
            chat_id, msg_id,
            reply_markup=kb_plans()
        )

    # --- Помощь ---
    elif data == "help":
        bot.edit_message_text(
            text_help(),
            chat_id, msg_id,
            reply_markup=kb_back()
        )

    # --- Мои покупки ---
    elif data == "my_purchases":
        purchases = db_get_user_purchases(user.id)
        if not purchases:
            bot.edit_message_text(
                "📭 <b>У вас пока нет покупок.</b>\n\nНажмите «Купить рекламу» чтобы начать!",
                chat_id, msg_id,
                reply_markup=kb_main_menu()
            )
            return
        text = "📋 <b>Ваши покупки:</b>\n\n"
        for i, p in enumerate(purchases[-10:], 1):
            text += f"{i}. {p['plan_title']}\n   ⭐ {p['price_stars']} | 📅 {p['date']}\n\n"
        bot.edit_message_text(text, chat_id, msg_id, reply_markup=kb_back())

    # --- Выбор конкретного тарифа ---
    elif data.startswith("select_plan:"):
        plan_id = data.split(":")[1]
        if plan_id not in AD_PLANS:
            bot.answer_callback_query(call.id, "❌ Тариф не найден", show_alert=True)
            return
        bot.edit_message_text(
            text_plan_info(plan_id),
            chat_id, msg_id,
            reply_markup=kb_confirm(plan_id)
        )

    # --- Оплата через Telegram Stars ---
    elif data.startswith("pay:"):
        plan_id = data.split(":")[1]
        plan    = AD_PLANS.get(plan_id)
        if not plan:
            bot.answer_callback_query(call.id, "❌ Тариф не найден", show_alert=True)
            return
        # Отправляем invoice (счёт) для оплаты Stars
        bot.send_invoice(
            chat_id       = chat_id,
            title         = plan["title"],
            description   = plan["description"],
            invoice_payload = f"ad:{plan_id}",  # служебные данные для проверки
            provider_token  = "",               # пустой — обязательно для Stars
            currency        = "XTR",            # XTR = Telegram Stars
            prices          = [LabeledPrice(plan["title"], plan["price_stars"])],
        )

# ============================
# ОБРАБОТЧИК ПЛАТЕЖЕЙ
# ============================

@bot.pre_checkout_query_handler(func=lambda query: True)
def handle_pre_checkout(pre_checkout_query):
    """
    Telegram присылает этот запрос ПЕРЕД списанием Stars.
    Обязательно отвечаем ok=True — иначе платёж не пройдёт!
    """
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)


@bot.message_handler(content_types=["successful_payment"])
def handle_successful_payment(message):
    """
    Вызывается ПОСЛЕ успешного списания Stars.
    Сохраняем покупку и уведомляем администратора.
    """
    payload = message.successful_payment.invoice_payload  # "ad:1day"
    plan_id = payload.split(":")[1]

    if plan_id not in AD_PLANS:
        bot.send_message(
            message.chat.id,
            "⚠️ Ошибка: тариф не найден. Обратитесь к администратору."
        )
        return

    user     = message.from_user
    purchase = db_save_purchase(
        user_id    = user.id,
        username   = user.username,
        first_name = user.first_name,
        plan_id    = plan_id,
    )

    # Подтверждение покупателю
    bot.send_message(
        message.chat.id,
        text_success(plan_id),
        reply_markup=kb_main_menu()
    )

    # Уведомление администратору
    bot.send_message(
        ADMIN_ID,
        text_admin_notify(user.id, user.username, user.first_name, purchase)
    )

# ============================
# ЗАПУСК БОТА
# ============================

if __name__ == "__main__":
    logging.basicConfig(
        level  = logging.INFO,
        format = "%(asctime)s | %(levelname)s | %(message)s"
    )
    print("✅ Бот запущен! Нажми Ctrl+C для остановки.")
    # none_stop=True — автоматически перезапускается при ошибках
    bot.infinity_polling(none_stop=True, timeout=60)
