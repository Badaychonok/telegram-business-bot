import os
from datetime import date, datetime, timedelta
from pathlib import Path

import telebot
from dotenv import load_dotenv
from telebot import types

import db

load_dotenv(Path(__file__).resolve().parent / ".env")

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
BUSINESS = os.environ.get("BUSINESS_NAME", "Барбершоп «Демо»")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML", threaded=False)
db.init()

WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
SLOTS = [f"{h:02d}:00" for h in range(10, 20)]
state = {}

BTN_BOOK = "📅 Записаться"
BTN_SHOP = "🛒 Магазин"
BTN_MY = "📋 Мои записи"
BTN_CART = "🧺 Корзина"
BTN_ABOUT = "ℹ️ О боте"


def money(value):
    return f"{value:,}".replace(",", " ") + " сум"


def main_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(BTN_BOOK, BTN_SHOP)
    kb.row(BTN_MY, BTN_CART)
    kb.row(BTN_ABOUT)
    return kb


def inline(rows):
    kb = types.InlineKeyboardMarkup()
    for row in rows:
        kb.row(*[types.InlineKeyboardButton(text, callback_data=data) for text, data in row])
    return kb


def day_label(d):
    return f"{WEEKDAYS[d.weekday()]}, {d.strftime('%d.%m')}"


def notify_admin(text, kb=None):
    if ADMIN_ID:
        bot.send_message(ADMIN_ID, text, reply_markup=kb)


@bot.message_handler(commands=["start"])
def start(message):
    state.pop(message.from_user.id, None)
    bot.send_message(
        message.chat.id,
        f"Здравствуйте, {message.from_user.first_name}! 👋\n\n"
        f"Это бот <b>{BUSINESS}</b>.\n"
        "Здесь можно записаться на услугу за минуту и заказать товары с доставкой.\n\n"
        "Выберите, что нужно, в меню ниже.",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == BTN_ABOUT)
def about(message):
    bot.send_message(
        message.chat.id,
        "<b>Демо-бот для бизнеса</b>\n\n"
        "• запись на услуги со свободными слотами\n"
        "• подтверждение записи администратором\n"
        "• магазин с корзиной и оформлением заказа\n"
        "• уведомления о заявках владельцу\n"
        "• панель администратора: /admin\n\n"
        "Разработка: Эмиль Бадаев, @badaychonok",
    )


@bot.message_handler(func=lambda m: m.text == BTN_BOOK)
def book_start(message):
    rows = [[(f"{s['title']} · {money(s['price'])}", f"svc:{s['id']}")] for s in db.services()]
    bot.send_message(message.chat.id, "Выберите услугу:", reply_markup=inline(rows))


@bot.callback_query_handler(func=lambda c: c.data.startswith("svc:"))
def book_service(call):
    service_id = int(call.data.split(":")[1])
    s = db.service(service_id)
    days, d = [], date.today()
    while len(days) < 7:
        if d.weekday() != 6:
            days.append(d)
        d += timedelta(days=1)
    rows = [[(day_label(x), f"day:{service_id}:{x.isoformat()}") for x in days[i:i + 2]] for i in range(0, 7, 2)]
    rows.append([("← Назад к услугам", "back:services")])
    bot.edit_message_text(
        f"<b>{s['title']}</b>\n{money(s['price'])} · {s['minutes']} мин\n\nВыберите день:",
        call.message.chat.id, call.message.message_id, reply_markup=inline(rows),
    )


@bot.callback_query_handler(func=lambda c: c.data == "back:services")
def back_services(call):
    rows = [[(f"{s['title']} · {money(s['price'])}", f"svc:{s['id']}")] for s in db.services()]
    bot.edit_message_text("Выберите услугу:", call.message.chat.id, call.message.message_id, reply_markup=inline(rows))


@bot.callback_query_handler(func=lambda c: c.data.startswith("day:"))
def book_day(call):
    _, service_id, day = call.data.split(":")
    busy = db.busy_times(day)
    now = datetime.now()
    free = [t for t in SLOTS if t not in busy and not (day == now.date().isoformat() and int(t[:2]) <= now.hour)]
    if not free:
        bot.answer_callback_query(call.id, "На этот день всё занято, выберите другой", show_alert=True)
        return
    rows = [[(t, f"time:{service_id}:{day}:{t}") for t in free[i:i + 4]] for i in range(0, len(free), 4)]
    rows.append([("← Другой день", f"svc:{service_id}")])
    d = date.fromisoformat(day)
    bot.edit_message_text(
        f"{day_label(d)} — свободное время:", call.message.chat.id, call.message.message_id, reply_markup=inline(rows)
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("time:"))
def book_time(call):
    _, service_id, day, hh, mm = call.data.split(":")
    time = f"{hh}:{mm}"
    if time in db.busy_times(day):
        bot.answer_callback_query(call.id, "Это время только что заняли, выберите другое", show_alert=True)
        return
    state[call.from_user.id] = {"flow": "book", "step": "name", "service_id": int(service_id), "day": day, "time": time}
    bot.edit_message_text(
        f"Вы выбрали {day_label(date.fromisoformat(day))} в {time}.", call.message.chat.id, call.message.message_id
    )
    bot.send_message(call.message.chat.id, "Как вас зовут?", reply_markup=types.ReplyKeyboardRemove())


def phone_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.add(types.KeyboardButton("📱 Отправить мой номер", request_contact=True))
    return kb


@bot.message_handler(content_types=["contact"])
def got_contact(message):
    handle_phone(message, message.contact.phone_number)


@bot.message_handler(
    func=lambda m: m.from_user.id in state and m.text and not m.text.startswith("/")
    and m.text not in (BTN_BOOK, BTN_SHOP, BTN_MY, BTN_CART, BTN_ABOUT)
)
def flow(message):
    st = state[message.from_user.id]
    if st["step"] == "name":
        st["name"] = message.text.strip()[:60]
        st["step"] = "phone"
        bot.send_message(message.chat.id, "Оставьте номер телефона: нажмите кнопку или напишите его.", reply_markup=phone_keyboard())
    elif st["step"] == "phone":
        handle_phone(message, message.text)
    elif st["step"] == "address":
        st["address"] = message.text.strip()[:200]
        finish_order(message, st)


def handle_phone(message, phone):
    st = state.get(message.from_user.id)
    if not st or st["step"] != "phone":
        return
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < 9:
        bot.send_message(message.chat.id, "Похоже, номер неполный. Напишите его целиком, например +998 90 123 45 67.")
        return
    st["phone"] = phone
    if st["flow"] == "book":
        finish_booking(message, st)
    else:
        st["step"] = "address"
        bot.send_message(message.chat.id, "Куда доставить заказ? Напишите адрес.", reply_markup=types.ReplyKeyboardRemove())


def finish_booking(message, st):
    if st["time"] in db.busy_times(st["day"]):
        state.pop(message.from_user.id, None)
        bot.send_message(message.chat.id, "Пока вы заполняли данные, это время заняли. Выберите другое.", reply_markup=main_menu())
        return
    booking_id = db.add_booking(message.from_user.id, st["service_id"], st["day"], st["time"], st["name"], st["phone"])
    state.pop(message.from_user.id, None)
    b = db.booking(booking_id)
    when = f"{day_label(date.fromisoformat(b['day']))} в {b['time']}"
    bot.send_message(
        message.chat.id,
        f"✅ <b>Вы записаны!</b>\n\n{b['service']}\n{when}\n{money(b['price'])}\n\n"
        "Администратор подтвердит запись, и вам придёт сообщение. Отменить запись можно в разделе «Мои записи».",
        reply_markup=main_menu(),
    )
    notify_admin(
        f"🆕 <b>Новая запись #{b['id']}</b>\n\n{b['service']}\n{when}\nКлиент: {b['name']}\nТелефон: {b['phone']}",
        inline([[("✅ Подтвердить", f"adm_ok:{b['id']}"), ("❌ Отменить", f"adm_no:{b['id']}")]]),
    )


@bot.message_handler(func=lambda m: m.text == BTN_MY)
def my_bookings(message):
    rows = db.user_bookings(message.from_user.id, date.today().isoformat())
    if not rows:
        bot.send_message(message.chat.id, "У вас пока нет предстоящих записей. Нажмите «📅 Записаться».")
        return
    status = {"new": "ждёт подтверждения", "confirmed": "подтверждена"}
    for b in rows:
        bot.send_message(
            message.chat.id,
            f"<b>{b['service']}</b>\n{day_label(date.fromisoformat(b['day']))} в {b['time']}\nСтатус: {status.get(b['status'], b['status'])}",
            reply_markup=inline([[("Отменить запись", f"cancel:{b['id']}")]]),
        )


@bot.callback_query_handler(func=lambda c: c.data.startswith("cancel:"))
def cancel_booking(call):
    b = db.booking(int(call.data.split(":")[1]))
    if not b or b["user_id"] != call.from_user.id:
        return
    db.set_booking_status(b["id"], "cancelled")
    bot.edit_message_text("Запись отменена.", call.message.chat.id, call.message.message_id)
    notify_admin(f"Клиент отменил запись #{b['id']}: {b['service']}, {b['day']} {b['time']}")


@bot.callback_query_handler(func=lambda c: c.data.startswith(("adm_ok:", "adm_no:")))
def admin_decide(call):
    if call.from_user.id != ADMIN_ID:
        return
    ok = call.data.startswith("adm_ok:")
    b = db.booking(int(call.data.split(":")[1]))
    db.set_booking_status(b["id"], "confirmed" if ok else "cancelled")
    when = f"{day_label(date.fromisoformat(b['day']))} в {b['time']}"
    bot.edit_message_text(
        call.message.html_text + ("\n\n✅ Подтверждено" if ok else "\n\n❌ Отменено"),
        call.message.chat.id, call.message.message_id,
    )
    bot.send_message(
        b["user_id"],
        f"✅ Ваша запись подтверждена: {b['service']}, {when}. Ждём вас!" if ok
        else f"К сожалению, запись на {when} отменена. Выберите, пожалуйста, другое время.",
    )


@bot.message_handler(func=lambda m: m.text == BTN_SHOP)
def shop(message):
    rows = [[(c, f"cat:{c}")] for c in db.categories()]
    bot.send_message(message.chat.id, "Выберите раздел каталога:", reply_markup=inline(rows))


def product_rows(category):
    rows = [[(f"{p['title']} · {money(p['price'])}", f"add:{p['id']}")] for p in db.products(category)]
    rows.append([("🧺 Корзина", "cart"), ("← Разделы", "cats")])
    return rows


@bot.callback_query_handler(func=lambda c: c.data == "cats")
def cats(call):
    rows = [[(c, f"cat:{c}")] for c in db.categories()]
    bot.edit_message_text("Выберите раздел каталога:", call.message.chat.id, call.message.message_id, reply_markup=inline(rows))


@bot.callback_query_handler(func=lambda c: c.data.startswith("cat:"))
def category(call):
    name = call.data.split(":", 1)[1]
    bot.edit_message_text(
        f"<b>{name}</b>\nНажмите на товар, чтобы добавить его в корзину.",
        call.message.chat.id, call.message.message_id, reply_markup=inline(product_rows(name)),
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("add:"))
def add_to_cart(call):
    p = db.product(int(call.data.split(":")[1]))
    db.cart_add(call.from_user.id, p["id"])
    bot.answer_callback_query(call.id, f"Добавлено: {p['title']}")


def cart_view(user_id):
    items = db.cart(user_id)
    if not items:
        return "Корзина пуста. Загляните в «🛒 Магазин».", None
    lines = [f"{i['title']} × {i['qty']} = {money(i['price'] * i['qty'])}" for i in items]
    total = sum(i["price"] * i["qty"] for i in items)
    rows = [[(f"➖ {i['title'][:22]}", f"dec:{i['id']}"), ("➕", f"inc:{i['id']}")] for i in items]
    rows.append([("🗑 Очистить", "clear"), ("✅ Оформить заказ", "checkout")])
    return "<b>Ваша корзина</b>\n\n" + "\n".join(lines) + f"\n\n<b>Итого: {money(total)}</b>", inline(rows)


@bot.message_handler(func=lambda m: m.text == BTN_CART)
def cart_message(message):
    text, kb = cart_view(message.from_user.id)
    bot.send_message(message.chat.id, text, reply_markup=kb)


@bot.callback_query_handler(func=lambda c: c.data in ("cart", "clear") or c.data.startswith(("inc:", "dec:")))
def cart_actions(call):
    if call.data == "clear":
        db.cart_clear(call.from_user.id)
    elif call.data.startswith(("inc:", "dec:")):
        db.cart_add(call.from_user.id, int(call.data.split(":")[1]), 1 if call.data.startswith("inc:") else -1)
    text, kb = cart_view(call.from_user.id)
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=kb)


@bot.callback_query_handler(func=lambda c: c.data == "checkout")
def checkout(call):
    if not db.cart(call.from_user.id):
        bot.answer_callback_query(call.id, "Корзина пуста")
        return
    state[call.from_user.id] = {"flow": "order", "step": "name"}
    bot.send_message(call.message.chat.id, "Оформляем заказ. Как вас зовут?", reply_markup=types.ReplyKeyboardRemove())


def finish_order(message, st):
    items = db.cart(message.from_user.id)
    total = sum(i["price"] * i["qty"] for i in items)
    lines = "\n".join(f"{i['title']} × {i['qty']}" for i in items)
    order_id = db.add_order(message.from_user.id, lines, total, st["name"], st["phone"], st["address"])
    db.cart_clear(message.from_user.id)
    state.pop(message.from_user.id, None)
    bot.send_message(
        message.chat.id,
        f"✅ <b>Заказ #{order_id} принят!</b>\n\n{lines}\n\n<b>Итого: {money(total)}</b>\n"
        "Мы свяжемся с вами для подтверждения доставки.",
        reply_markup=main_menu(),
    )
    notify_admin(
        f"🛒 <b>Новый заказ #{order_id}</b>\n\n{lines}\nИтого: {money(total)}\n\n"
        f"Клиент: {st['name']}\nТелефон: {st['phone']}\nАдрес: {st['address']}",
        inline([[("✅ Принять", f"ord_ok:{order_id}"), ("❌ Отклонить", f"ord_no:{order_id}")]]),
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith(("ord_ok:", "ord_no:")))
def order_decide(call):
    if call.from_user.id != ADMIN_ID:
        return
    ok = call.data.startswith("ord_ok:")
    o = db.order(int(call.data.split(":")[1]))
    db.set_order_status(o["id"], "accepted" if ok else "rejected")
    bot.edit_message_text(
        call.message.html_text + ("\n\n✅ Принят" if ok else "\n\n❌ Отклонён"), call.message.chat.id, call.message.message_id
    )
    bot.send_message(
        o["user_id"],
        f"Ваш заказ #{o['id']} принят, скоро свяжемся по доставке." if ok
        else f"К сожалению, заказ #{o['id']} не может быть выполнен. Мы свяжемся с вами.",
    )


@bot.message_handler(commands=["admin"])
def admin(message):
    if message.from_user.id != ADMIN_ID:
        bot.send_message(
            message.chat.id,
            "Это раздел владельца бизнеса: записи на сегодня и новые заказы. "
            "В демо-версии он доступен только разработчику.",
        )
        return
    today = date.today()
    lines = [f"<b>Записи на сегодня, {day_label(today)}:</b>"]
    bookings = db.bookings_for(today.isoformat())
    lines += [f"{b['time']} — {b['service']}, {b['name']}, {b['phone']}" for b in bookings] or ["нет записей"]
    lines.append("\n<b>Новые заказы:</b>")
    orders = db.new_orders()
    lines += [f"#{o['id']} — {money(o['total'])}, {o['name']}, {o['phone']}" for o in orders] or ["нет новых заказов"]
    bot.send_message(message.chat.id, "\n".join(lines))


@bot.message_handler(func=lambda m: True)
def fallback(message):
    bot.send_message(message.chat.id, "Выберите действие в меню ниже 👇", reply_markup=main_menu())
