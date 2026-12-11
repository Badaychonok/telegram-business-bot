<p align="center">
  <img src="./assets/banner.svg" width="100%" alt="Business Bot">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-0b0f0c?style=flat-square&logo=python&logoColor=39d353">
  <img src="https://img.shields.io/badge/pyTelegramBotAPI-0b0f0c?style=flat-square&logo=telegram&logoColor=39d353">
  <img src="https://img.shields.io/badge/Flask-0b0f0c?style=flat-square&logo=flask&logoColor=39d353">
  <img src="https://img.shields.io/badge/SQLite-0b0f0c?style=flat-square&logo=sqlite&logoColor=39d353">
</p>

Telegram-бот на Python (pyTelegramBotAPI): запись на услуги со свободными слотами и подтверждением администратором, магазин с корзиной и оформлением заказа, уведомления владельцу, панель /admin. Интерфейс на русском и узбекском.

Демо: [@emildev_business_bot](https://t.me/emildev_business_bot) — работает 24/7.

## Стек

Python, pyTelegramBotAPI, Flask (вебхук), SQLite, PythonAnywhere.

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
