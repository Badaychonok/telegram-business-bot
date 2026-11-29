from bot import bot

if __name__ == "__main__":
    bot.remove_webhook()
    print("Бот запущен. Остановить: Ctrl+C")
    bot.infinity_polling(skip_pending=True)
