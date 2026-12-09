TEXTS = {
    "ru": {
        "weekdays": ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
        "currency": "сум",
        "minutes": "мин",
        "btn_book": "📅 Записаться",
        "btn_shop": "🛒 Магазин",
        "btn_my": "📋 Мои записи",
        "btn_cart": "🧺 Корзина",
        "btn_about": "ℹ️ О боте",
        "btn_lang": "🌐 Язык",
        "lang_saved": "Язык: русский 🇷🇺",
        "welcome": "Здравствуйте, {name}! 👋\n\nЭто бот <b>{business}</b>.\n"
        "Здесь можно записаться на услугу за минуту и заказать товары с доставкой.\n\n"
        "Выберите, что нужно, в меню ниже.",
        "about": "<b>Демо-бот для бизнеса</b>\n\n"
        "• запись на услуги со свободными слотами\n"
        "• подтверждение записи администратором\n"
        "• магазин с корзиной и оформлением заказа\n"
        "• уведомления о заявках владельцу\n"
        "• два языка: русский и узбекский\n"
        "• панель администратора: /admin\n\n"
        "Разработка: Эмиль Бадаев, @badaychonok",
        "choose_service": "Выберите услугу:",
        "choose_day": "Выберите день:",
        "back_services": "← Назад к услугам",
        "day_full": "На этот день всё занято, выберите другой",
        "free_time": "{day} — свободное время:",
        "other_day": "← Другой день",
        "time_taken": "Это время только что заняли, выберите другое",
        "you_chose": "Вы выбрали {day} в {time}.",
        "ask_name": "Как вас зовут?",
        "ask_phone": "Оставьте номер телефона: нажмите кнопку или напишите его.",
        "btn_phone": "📱 Отправить мой номер",
        "bad_phone": "Похоже, номер неполный. Напишите его целиком, например +998 90 123 45 67.",
        "ask_address": "Куда доставить заказ? Напишите адрес.",
        "slot_lost": "Пока вы заполняли данные, это время заняли. Выберите другое.",
        "at": "в",
        "booked": "✅ <b>Вы записаны!</b>\n\n{service}\n{when}\n{price}\n\n"
        "Администратор подтвердит запись, и вам придёт сообщение. Отменить запись можно в разделе «Мои записи».",
        "no_bookings": "У вас пока нет предстоящих записей. Нажмите «📅 Записаться».",
        "status_new": "ждёт подтверждения",
        "status_confirmed": "подтверждена",
        "status": "Статус",
        "cancel_btn": "Отменить запись",
        "cancelled": "Запись отменена.",
        "confirmed_msg": "✅ Ваша запись подтверждена: {service}, {when}. Ждём вас!",
        "rejected_msg": "К сожалению, запись на {when} отменена. Выберите, пожалуйста, другое время.",
        "choose_cat": "Выберите раздел каталога:",
        "cat_hint": "Нажмите на товар, чтобы добавить его в корзину.",
        "btn_sections": "← Разделы",
        "added": "Добавлено: {title}",
        "cart_empty": "Корзина пуста. Загляните в «🛒 Магазин».",
        "cart_title": "Ваша корзина",
        "total": "Итого",
        "btn_clear": "🗑 Очистить",
        "btn_checkout": "✅ Оформить заказ",
        "cart_empty_short": "Корзина пуста",
        "checkout": "Оформляем заказ. Как вас зовут?",
        "order_done": "✅ <b>Заказ #{id} принят!</b>\n\n{lines}\n\n<b>Итого: {total}</b>\n"
        "Мы свяжемся с вами для подтверждения доставки.",
        "order_ok": "Ваш заказ #{id} принят, скоро свяжемся по доставке.",
        "order_no": "К сожалению, заказ #{id} не может быть выполнен. Мы свяжемся с вами.",
        "admin_only": "Это раздел владельца бизнеса: записи на сегодня и новые заказы. "
        "В демо-версии он доступен только разработчику.",
        "fallback": "Выберите действие в меню ниже 👇",
    },
    "uz": {
        "weekdays": ["Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"],
        "currency": "so'm",
        "minutes": "daq",
        "btn_book": "📅 Yozilish",
        "btn_shop": "🛒 Do'kon",
        "btn_my": "📋 Yozuvlarim",
        "btn_cart": "🧺 Savat",
        "btn_about": "ℹ️ Bot haqida",
        "btn_lang": "🌐 Til",
        "lang_saved": "Til: o'zbekcha 🇺🇿",
        "welcome": "Assalomu alaykum, {name}! 👋\n\nBu <b>{business}</b> boti.\n"
        "Bu yerda bir daqiqada xizmatga yozilish va mahsulotlarni yetkazib berish bilan buyurtma qilish mumkin.\n\n"
        "Quyidagi menyudan keraklisini tanlang.",
        "about": "<b>Biznes uchun demo-bot</b>\n\n"
        "• bo'sh vaqtlar bilan xizmatga yozilish\n"
        "• yozuvni administrator tasdiqlaydi\n"
        "• savat va buyurtma rasmiylashtirish bilan do'kon\n"
        "• arizalar haqida egasiga xabar\n"
        "• ikki til: rus va o'zbek\n"
        "• administrator paneli: /admin\n\n"
        "Ishlab chiquvchi: Emil Badayev, @badaychonok",
        "choose_service": "Xizmatni tanlang:",
        "choose_day": "Kunni tanlang:",
        "back_services": "← Xizmatlarga qaytish",
        "day_full": "Bu kunga hammasi band, boshqa kunni tanlang",
        "free_time": "{day} — bo'sh vaqtlar:",
        "other_day": "← Boshqa kun",
        "time_taken": "Bu vaqtni hozirgina band qilishdi, boshqasini tanlang",
        "you_chose": "Siz {day}, soat {time} ni tanladingiz.",
        "ask_name": "Ismingiz nima?",
        "ask_phone": "Telefon raqamingizni qoldiring: tugmani bosing yoki raqamni yozing.",
        "btn_phone": "📱 Raqamimni yuborish",
        "bad_phone": "Raqam to'liq emasga o'xshaydi. To'liq yozing, masalan +998 90 123 45 67.",
        "ask_address": "Buyurtmani qayerga yetkazib beraylik? Manzilni yozing.",
        "slot_lost": "Siz ma'lumot kiritayotganingizda bu vaqt band bo'lib qoldi. Boshqasini tanlang.",
        "at": "soat",
        "booked": "✅ <b>Siz yozildingiz!</b>\n\n{service}\n{when}\n{price}\n\n"
        "Administrator yozuvni tasdiqlaydi va sizga xabar keladi. Yozuvni «Yozuvlarim» bo'limida bekor qilish mumkin.",
        "no_bookings": "Sizda hozircha yaqin yozuvlar yo'q. «📅 Yozilish» tugmasini bosing.",
        "status_new": "tasdiqlash kutilmoqda",
        "status_confirmed": "tasdiqlandi",
        "status": "Holat",
        "cancel_btn": "Yozuvni bekor qilish",
        "cancelled": "Yozuv bekor qilindi.",
        "confirmed_msg": "✅ Yozuvingiz tasdiqlandi: {service}, {when}. Sizni kutamiz!",
        "rejected_msg": "Afsuski, {when} dagi yozuv bekor qilindi. Iltimos, boshqa vaqtni tanlang.",
        "choose_cat": "Katalog bo'limini tanlang:",
        "cat_hint": "Savatga qo'shish uchun mahsulotni bosing.",
        "btn_sections": "← Bo'limlar",
        "added": "Qo'shildi: {title}",
        "cart_empty": "Savat bo'sh. «🛒 Do'kon» bo'limiga kiring.",
        "cart_title": "Savatingiz",
        "total": "Jami",
        "btn_clear": "🗑 Tozalash",
        "btn_checkout": "✅ Buyurtma berish",
        "cart_empty_short": "Savat bo'sh",
        "checkout": "Buyurtmani rasmiylashtiramiz. Ismingiz nima?",
        "order_done": "✅ <b>#{id} buyurtma qabul qilindi!</b>\n\n{lines}\n\n<b>Jami: {total}</b>\n"
        "Yetkazib berishni tasdiqlash uchun siz bilan bog'lanamiz.",
        "order_ok": "#{id} buyurtmangiz qabul qilindi, tez orada yetkazib berish bo'yicha bog'lanamiz.",
        "order_no": "Afsuski, #{id} buyurtmani bajarib bo'lmaydi. Siz bilan bog'lanamiz.",
        "admin_only": "Bu biznes egasining bo'limi: bugungi yozuvlar va yangi buyurtmalar. "
        "Demo-versiyada u faqat ishlab chiquvchiga ochiq.",
        "fallback": "Quyidagi menyudan amalni tanlang 👇",
    },
}

NAMES_UZ = {
    "Барбершоп «Демо»": "Barbershop «Demo»",
    "Мужская стрижка": "Erkaklar soch turmagi",
    "Стрижка + борода": "Soch turmagi + soqol",
    "Детская стрижка": "Bolalar soch turmagi",
    "Окрашивание": "Soch bo'yash",
    "Укладка": "Soch turmaklash",
    "Уход": "Parvarish",
    "Стайлинг": "Stayling",
    "Аксессуары": "Aksessuarlar",
    "Шампунь для волос 250 мл": "Soch uchun shampun 250 ml",
    "Бальзам для бороды 50 мл": "Soqol uchun balzam 50 ml",
    "Масло для бороды 30 мл": "Soqol uchun moy 30 ml",
    "Глина для укладки 100 г": "Turmaklash uchun loy 100 g",
    "Паста матовая 75 г": "Mat pasta 75 g",
    "Спрей с морской солью": "Dengiz tuzli sprey",
    "Расчёска деревянная": "Yog'och taroq",
    "Подарочный сертификат": "Sovg'a sertifikati",
}


def name(lang, title):
    return NAMES_UZ.get(title, title) if lang == "uz" else title
