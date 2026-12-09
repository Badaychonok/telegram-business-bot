import os
from datetime import date, datetime, timedelta
from pathlib import Path

import telebot
from dotenv import load_dotenv
from telebot import apihelper, types

import db
from texts import TEXTS, name

load_dotenv(Path(__file__).resolve().parent / ".env")

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
BUSINESS = os.environ.get("BUSINESS_NAME", "Барбершоп «Демо»")

apihelper.RETRY_ON_ERROR = True
apihelper.MAX_RETRIES = 4
apihelper.RETRY_TIMEOUT = 1

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML", threaded=False)
db.init()

SLOTS = [f"{h:02d}:00" for h in range(10, 20)]
state = {}


def lang_of(user_id):
    return db.get_lang(user_id) or "ru"


def t(user_id, key, **kwargs):
    text = TEXTS[lang_of(user_id)][key]
    return text.format(**kwargs) if kwargs else text


def buttons(key):
    return {TEXTS[lang][key] for lang in TEXTS}


def is_btn(key):
    return lambda m: m.text in buttons(key)


MENU_BUTTONS = set().union(*(buttons(k) for k in ("btn_book", "btn_shop", "btn_my", "btn_cart", "btn_about", "btn_lang")))


def money(user_id, value):
    return f"{value:,}".replace(",", " ") + " " + t(user_id, "currency")


def main_menu(user_id):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(t(user_id, "btn_book"), t(user_id, "btn_shop"))
    kb.row(t(user_id, "btn_my"), t(user_id, "btn_cart"))
    kb.row(t(user_id, "btn_about"), t(user_id, "btn_lang"))
    return kb


def inline(rows):
    kb = types.InlineKeyboardMarkup()
    for row in rows:
        kb.row(*[types.InlineKeyboardButton(text, callback_data=data) for text, data in row])
    return kb


def day_label(user_id, d):
    return f"{t(user_id, 'weekdays')[d.weekday()]}, {d.strftime('%d.%m')}"


def when_label(user_id, day, time):
    return f"{day_label(user_id, date.fromisoformat(day))} {t(user_id, 'at')} {time}"


def notify_admin(text, kb=None):
    if ADMIN_ID:
        bot.send_message(ADMIN_ID, text, reply_markup=kb)


def lang_keyboard():
    return inline([[("🇷🇺 Русский", "lang:ru"), ("🇺🇿 O'zbekcha", "lang:uz")]])


def send_welcome(chat_id, user):
    bot.send_message(
        chat_id,
        t(user.id, "welcome", name=user.first_name, business=name(lang_of(user.id), BUSINESS)),
        reply_markup=main_menu(user.id),
    )


@bot.message_handler(commands=["start"])
def start(message):
    state.pop(message.from_user.id, None)
    if not db.get_lang(message.from_user.id):
        bot.send_message(message.chat.id, "Выберите язык / Tilni tanlang:", reply_markup=lang_keyboard())
        return
    send_welcome(message.chat.id, message.from_user)


@bot.message_handler(commands=["lang"])
@bot.message_handler(func=is_btn("btn_lang"))
def choose_lang(message):
    bot.send_message(message.chat.id, "Выберите язык / Tilni tanlang:", reply_markup=lang_keyboard())


@bot.callback_query_handler(func=lambda c: c.data.startswith("lang:"))
def set_lang(call):
    db.set_lang(call.from_user.id, call.data.split(":")[1])
    bot.edit_message_text(t(call.from_user.id, "lang_saved"), call.message.chat.id, call.message.message_id)
    send_welcome(call.message.chat.id, call.from_user)


@bot.message_handler(func=is_btn("btn_about"))
def about(message):
    bot.send_message(message.chat.id, t(message.from_user.id, "about"))


def service_rows(user_id):
    lang = lang_of(user_id)
    return [[(f"{name(lang, s['title'])} · {money(user_id, s['price'])}", f"svc:{s['id']}")] for s in db.services()]


@bot.message_handler(func=is_btn("btn_book"))
def book_start(message):
    uid = message.from_user.id
    bot.send_message(message.chat.id, t(uid, "choose_service"), reply_markup=inline(service_rows(uid)))


@bot.callback_query_handler(func=lambda c: c.data.startswith("svc:"))
def book_service(call):
    uid = call.from_user.id
    service_id = int(call.data.split(":")[1])
    s = db.service(service_id)
    days, d = [], date.today()
    while len(days) < 7:
        if d.weekday() != 6:
            days.append(d)
        d += timedelta(days=1)
    rows = [[(day_label(uid, x), f"day:{service_id}:{x.isoformat()}") for x in days[i:i + 2]] for i in range(0, 7, 2)]
    rows.append([(t(uid, "back_services"), "back:services")])
    bot.edit_message_text(
        f"<b>{name(lang_of(uid), s['title'])}</b>\n{money(uid, s['price'])} · {s['minutes']} {t(uid, 'minutes')}\n\n"
        f"{t(uid, 'choose_day')}",
        call.message.chat.id, call.message.message_id, reply_markup=inline(rows),
    )


@bot.callback_query_handler(func=lambda c: c.data == "back:services")
def back_services(call):
    uid = call.from_user.id
    bot.edit_message_text(
        t(uid, "choose_service"), call.message.chat.id, call.message.message_id, reply_markup=inline(service_rows(uid))
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("day:"))
def book_day(call):
    uid = call.from_user.id
    _, service_id, day = call.data.split(":")
    busy = db.busy_times(day)
    now = datetime.now()
    free = [x for x in SLOTS if x not in busy and not (day == now.date().isoformat() and int(x[:2]) <= now.hour)]
    if not free:
        bot.answer_callback_query(call.id, t(uid, "day_full"), show_alert=True)
        return
    rows = [[(x, f"time:{service_id}:{day}:{x}") for x in free[i:i + 4]] for i in range(0, len(free), 4)]
    rows.append([(t(uid, "other_day"), f"svc:{service_id}")])
    bot.edit_message_text(
        t(uid, "free_time", day=day_label(uid, date.fromisoformat(day))),
        call.message.chat.id, call.message.message_id, reply_markup=inline(rows),
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("time:"))
def book_time(call):
    uid = call.from_user.id
    _, service_id, day, hh, mm = call.data.split(":")
    time = f"{hh}:{mm}"
    if time in db.busy_times(day):
        bot.answer_callback_query(call.id, t(uid, "time_taken"), show_alert=True)
        return
    state[uid] = {"flow": "book", "step": "name", "service_id": int(service_id), "day": day, "time": time}
    bot.edit_message_text(
        t(uid, "you_chose", day=day_label(uid, date.fromisoformat(day)), time=time),
        call.message.chat.id, call.message.message_id,
    )
    bot.send_message(call.message.chat.id, t(uid, "ask_name"), reply_markup=types.ReplyKeyboardRemove())


def phone_keyboard(user_id):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.add(types.KeyboardButton(t(user_id, "btn_phone"), request_contact=True))
    return kb


@bot.message_handler(content_types=["contact"])
def got_contact(message):
    handle_phone(message, message.contact.phone_number)


@bot.message_handler(
    func=lambda m: m.from_user.id in state and m.text and not m.text.startswith("/") and m.text not in MENU_BUTTONS
)
def flow(message):
    uid = message.from_user.id
    st = state[uid]
    if st["step"] == "name":
        st["name"] = message.text.strip()[:60]
        st["step"] = "phone"
        bot.send_message(message.chat.id, t(uid, "ask_phone"), reply_markup=phone_keyboard(uid))
    elif st["step"] == "phone":
        handle_phone(message, message.text)
    elif st["step"] == "address":
        st["address"] = message.text.strip()[:200]
        finish_order(message, st)


def handle_phone(message, phone):
    uid = message.from_user.id
    st = state.get(uid)
    if not st or st["step"] != "phone":
        return
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < 9:
        bot.send_message(message.chat.id, t(uid, "bad_phone"))
        return
    st["phone"] = phone
    if st["flow"] == "book":
        finish_booking(message, st)
    else:
        st["step"] = "address"
        bot.send_message(message.chat.id, t(uid, "ask_address"), reply_markup=types.ReplyKeyboardRemove())


def finish_booking(message, st):
    uid = message.from_user.id
    if st["time"] in db.busy_times(st["day"]):
        state.pop(uid, None)
        bot.send_message(message.chat.id, t(uid, "slot_lost"), reply_markup=main_menu(uid))
        return
    booking_id = db.add_booking(uid, st["service_id"], st["day"], st["time"], st["name"], st["phone"])
    state.pop(uid, None)
    b = db.booking(booking_id)
    bot.send_message(
        message.chat.id,
        t(uid, "booked", service=name(lang_of(uid), b["service"]), when=when_label(uid, b["day"], b["time"]),
          price=money(uid, b["price"])),
        reply_markup=main_menu(uid),
    )
    notify_admin(
        f"🆕 <b>Новая запись #{b['id']}</b>\n\n{b['service']}\n{when_label(ADMIN_ID, b['day'], b['time'])}\n"
        f"Клиент: {b['name']}\nТелефон: {b['phone']}",
        inline([[("✅ Подтвердить", f"adm_ok:{b['id']}"), ("❌ Отменить", f"adm_no:{b['id']}")]]),
    )


@bot.message_handler(func=is_btn("btn_my"))
def my_bookings(message):
    uid = message.from_user.id
    rows = db.user_bookings(uid, date.today().isoformat())
    if not rows:
        bot.send_message(message.chat.id, t(uid, "no_bookings"))
        return
    for b in rows:
        status = t(uid, f"status_{b['status']}") if b["status"] in ("new", "confirmed") else b["status"]
        bot.send_message(
            message.chat.id,
            f"<b>{name(lang_of(uid), b['service'])}</b>\n{when_label(uid, b['day'], b['time'])}\n{t(uid, 'status')}: {status}",
            reply_markup=inline([[(t(uid, "cancel_btn"), f"cancel:{b['id']}")]]),
        )


@bot.callback_query_handler(func=lambda c: c.data.startswith("cancel:"))
def cancel_booking(call):
    b = db.booking(int(call.data.split(":")[1]))
    if not b or b["user_id"] != call.from_user.id:
        return
    db.set_booking_status(b["id"], "cancelled")
    bot.edit_message_text(t(call.from_user.id, "cancelled"), call.message.chat.id, call.message.message_id)
    notify_admin(f"Клиент отменил запись #{b['id']}: {b['service']}, {b['day']} {b['time']}")


@bot.callback_query_handler(func=lambda c: c.data.startswith(("adm_ok:", "adm_no:")))
def admin_decide(call):
    if call.from_user.id != ADMIN_ID:
        return
    ok = call.data.startswith("adm_ok:")
    b = db.booking(int(call.data.split(":")[1]))
    db.set_booking_status(b["id"], "confirmed" if ok else "cancelled")
    bot.edit_message_text(
        call.message.html_text + ("\n\n✅ Подтверждено" if ok else "\n\n❌ Отменено"),
        call.message.chat.id, call.message.message_id,
    )
    uid = b["user_id"]
    when = when_label(uid, b["day"], b["time"])
    bot.send_message(
        uid,
        t(uid, "confirmed_msg", service=name(lang_of(uid), b["service"]), when=when) if ok
        else t(uid, "rejected_msg", when=when),
    )


def category_rows(user_id):
    lang = lang_of(user_id)
    return [[(name(lang, c), f"cat:{c}")] for c in db.categories()]


@bot.message_handler(func=is_btn("btn_shop"))
def shop(message):
    uid = message.from_user.id
    bot.send_message(message.chat.id, t(uid, "choose_cat"), reply_markup=inline(category_rows(uid)))


def product_rows(user_id, category):
    lang = lang_of(user_id)
    rows = [[(f"{name(lang, p['title'])} · {money(user_id, p['price'])}", f"add:{p['id']}")] for p in db.products(category)]
    rows.append([(t(user_id, "btn_cart"), "cart"), (t(user_id, "btn_sections"), "cats")])
    return rows


@bot.callback_query_handler(func=lambda c: c.data == "cats")
def cats(call):
    uid = call.from_user.id
    bot.edit_message_text(
        t(uid, "choose_cat"), call.message.chat.id, call.message.message_id, reply_markup=inline(category_rows(uid))
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("cat:"))
def category(call):
    uid = call.from_user.id
    cat = call.data.split(":", 1)[1]
    bot.edit_message_text(
        f"<b>{name(lang_of(uid), cat)}</b>\n{t(uid, 'cat_hint')}",
        call.message.chat.id, call.message.message_id, reply_markup=inline(product_rows(uid, cat)),
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("add:"))
def add_to_cart(call):
    uid = call.from_user.id
    p = db.product(int(call.data.split(":")[1]))
    db.cart_add(uid, p["id"])
    bot.answer_callback_query(call.id, t(uid, "added", title=name(lang_of(uid), p["title"])))


def cart_view(user_id):
    items = db.cart(user_id)
    if not items:
        return t(user_id, "cart_empty"), None
    lang = lang_of(user_id)
    lines = [f"{name(lang, i['title'])} × {i['qty']} = {money(user_id, i['price'] * i['qty'])}" for i in items]
    total = sum(i["price"] * i["qty"] for i in items)
    rows = [[(f"➖ {name(lang, i['title'])[:22]}", f"dec:{i['id']}"), ("➕", f"inc:{i['id']}")] for i in items]
    rows.append([(t(user_id, "btn_clear"), "clear"), (t(user_id, "btn_checkout"), "checkout")])
    text = f"<b>{t(user_id, 'cart_title')}</b>\n\n" + "\n".join(lines)
    return text + f"\n\n<b>{t(user_id, 'total')}: {money(user_id, total)}</b>", inline(rows)


@bot.message_handler(func=is_btn("btn_cart"))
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
    uid = call.from_user.id
    if not db.cart(uid):
        bot.answer_callback_query(call.id, t(uid, "cart_empty_short"))
        return
    state[uid] = {"flow": "order", "step": "name"}
    bot.send_message(call.message.chat.id, t(uid, "checkout"), reply_markup=types.ReplyKeyboardRemove())


def finish_order(message, st):
    uid = message.from_user.id
    items = db.cart(uid)
    total = sum(i["price"] * i["qty"] for i in items)
    lines = "\n".join(f"{i['title']} × {i['qty']}" for i in items)
    order_id = db.add_order(uid, lines, total, st["name"], st["phone"], st["address"])
    db.cart_clear(uid)
    state.pop(uid, None)
    lang = lang_of(uid)
    user_lines = "\n".join(f"{name(lang, i['title'])} × {i['qty']}" for i in items)
    bot.send_message(
        message.chat.id,
        t(uid, "order_done", id=order_id, lines=user_lines, total=money(uid, total)),
        reply_markup=main_menu(uid),
    )
    notify_admin(
        f"🛒 <b>Новый заказ #{order_id}</b>\n\n{lines}\nИтого: {money(ADMIN_ID, total)}\n\n"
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
    uid = o["user_id"]
    bot.send_message(uid, t(uid, "order_ok" if ok else "order_no", id=o["id"]))


@bot.message_handler(commands=["admin"])
def admin(message):
    uid = message.from_user.id
    if uid != ADMIN_ID:
        bot.send_message(message.chat.id, t(uid, "admin_only"))
        return
    today = date.today()
    lines = [f"<b>Записи на сегодня, {day_label(uid, today)}:</b>"]
    bookings = db.bookings_for(today.isoformat())
    lines += [f"{b['time']} — {b['service']}, {b['name']}, {b['phone']}" for b in bookings] or ["нет записей"]
    lines.append("\n<b>Новые заказы:</b>")
    orders = db.new_orders()
    lines += [f"#{o['id']} — {money(uid, o['total'])}, {o['name']}, {o['phone']}" for o in orders] or ["нет новых заказов"]
    bot.send_message(message.chat.id, "\n".join(lines))


@bot.message_handler(func=lambda m: True)
def fallback(message):
    uid = message.from_user.id
    bot.send_message(message.chat.id, t(uid, "fallback"), reply_markup=main_menu(uid))
