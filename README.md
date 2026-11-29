# Демо-бот для бизнеса

Telegram-бот на Python (pyTelegramBotAPI): запись на услуги со свободными слотами и подтверждением администратором, магазин с корзиной и оформлением заказа, уведомления владельцу, панель /admin.

## Запуск на компьютере

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python run_polling.py
```

В .env указать BOT_TOKEN (от @BotFather) и ADMIN_ID (свой Telegram ID, узнать у @userinfobot).

## Сервер

flask_app.py — приложение для вебхука (PythonAnywhere). После запуска открыть /set-webhook/<секрет>.
