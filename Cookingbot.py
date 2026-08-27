import os
from deep_translator import GoogleTranslator
from flask import Flask, request
import requests
import telebot

TOKEN = '8825878133:AAGmb7qfgjDLWs1_i_4SzS0pdj_9Rp7UcXQ'
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

to_en = GoogleTranslator(source='auto', target='en')
to_ru = GoogleTranslator(source='en', target='ru')


# Обработка входящих сообщений от Telegram через Webhook
@app.route('/' + TOKEN, methods=['POST'])
def getMessage():
  json_string = request.stream.read().decode('utf-8')
  update = telebot.types.Update.de_json(json_string)
  bot.process_new_updates([update])
  return '!', 200


@app.route('/')
def webhook():
  bot.remove_webhook()
  # Автоматически получаем URL сервиса на Render
  render_url = os.environ.get('RENDER_EXTERNAL_URL')
  if render_url:
    bot.set_webhook(url=render_url + '/' + TOKEN)
  return 'Бот работает через Webhook!', 200


@bot.message_handler(commands=['start'])
def start(message):
  bot.send_message(
      message.chat.id,
      'Напишите название блюда на русском (например: блины, пицца, суп,'
      ' пирог):',
  )


@bot.message_handler(content_types=['text'])
def send_recipe(message):
  user_text = message.text.strip()

  try:
    query_en = to_en.translate(user_text)
  except Exception:
    query_en = user_text

  url = f'https://www.themealdb.com/api/json/v1/1/search.php?s={query_en}'
  data = requests.get(url).json()
  meals = data.get('meals')

  if meals:
    meal = meals[0]
    bot.send_message(message.chat.id, 'Перевожу и загружаю полный рецепт...')

    title_ru = to_ru.translate(meal['strMeal'])
    full_recipe_ru = to_ru.translate(meal['strInstructions'])

    bot.send_photo(
        message.chat.id,
        photo=meal['strMealThumb'],
        caption=f" <b>{title_ru}</b>",
        parse_mode='HTML',
    )

    bot.send_message(
        message.chat.id,
        f' <b>Инструкция по приготовлению:</b>\n\n{full_recipe_ru}',
        parse_mode='HTML',
    )
  else:
    bot.send_message(
        message.chat.id, f"К сожалению, по запросу '{user_text}' ничего не найдено."
    )


if __name__ == '__main__':
  port = int(os.environ.get('PORT', 5000))
  app.run(host='0.0.0.0', port=port)

# 3. Запуск сервера и бота
if __name__ == '__main__':
  keep_alive()
  bot.infinity_polling(none_stop=True)
