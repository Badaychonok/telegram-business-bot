import os

import telebot
from flask import Flask, abort, request

from bot import BOT_TOKEN, bot

app = Flask(__name__)
SECRET = os.environ.get("WEBHOOK_SECRET", BOT_TOKEN.split(":")[0])


@app.route("/")
def index():
    return "Demo bot is running"


@app.route(f"/webhook/{SECRET}", methods=["POST"])
def webhook():
    if request.headers.get("content-type") != "application/json":
        abort(403)
    update = telebot.types.Update.de_json(request.get_data().decode("utf-8"))
    try:
        bot.process_new_updates([update])
    except Exception:
        app.logger.exception("update failed")
    return ""


@app.route(f"/set-webhook/{SECRET}")
def set_webhook():
    url = request.url_root.replace("http://", "https://") + f"webhook/{SECRET}"
    bot.remove_webhook()
    bot.set_webhook(url=url)
    return f"Webhook set: {url}"
