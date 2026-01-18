import telebot
import requests
import json

# Токен от BotFather
TOKEN = '7970021661:AAGlBdhyRePnKZDZEZ3IyNN0s0CvLCyeDmA'

# OpenRouter API ключ
OPENROUTER_API_KEY = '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'

# Словарь для хранения состояния бота в каждом чате
bot_active = {}

bot = telebot.TeleBot(TOKEN)

# Функция для общения с OpenRouter AI
def ask_ai(question):
    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/telegram-bot",
                "X-Title": "Telegram Bot"
            },
            json={
                "model": "xiaomi/mimo-v2-flash:free",
                "messages": [
                    {"role": "system", "content": "Ты дружелюбный помощник в Telegram группе. Отвечай кратко и по делу на русском языке."},
                    {"role": "user", "content": question}
                ]
            }
        )
        
        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content']
        else:
            # Если AI не работает - отвечаем сами
            return get_simple_answer(question)
    except Exception as e:
        # Если ошибка - отвечаем сами
        return get_simple_answer(question)

# Простые ответы без AI
def get_simple_answer(text):
    text_lower = text.lower()
    
    if 'привет' in text_lower or 'здравствуй' in text_lower:
        return 'Привет! 👋 Чем могу помочь?'
    elif 'как дела' in text_lower:
        return 'Отлично! А у тебя как? 😊'
    elif 'спасибо' in text_lower:
        return 'Пожалуйста! 😊'
    elif 'пока' in text_lower:
        return 'Пока! Возвращайся! 👋'
    elif 'кто ты' in text_lower or 'что ты' in text_lower:
        return 'Я бот-помощник! Всегда готов помочь! 🤖'
    elif '?' in text:
        return 'Хороший вопрос! 🤔 Постараюсь помочь!'
    else:
        return 'Понял тебя! 👍 Чем ещё помочь?'

bot = telebot.TeleBot(TOKEN)

# Команда /start
@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, f'Привет, {message.from_user.first_name}! 👋\nЯ бот, который всегда отвечает!\nПиши что хочешь!')

# Команда /help
@bot.message_handler(commands=['help'])
def help_command(message):
    chat_type = message.chat.type
    
    if chat_type in ['group', 'supergroup']:
        bot.reply_to(message, '''
📋 Как использовать в группе:

1️⃣ Напиши "botauto" + твой вопрос
   Пример: botauto как дела?

2️⃣ Или упомяни меня @username
   Пример: @bot_username помоги

Я отвечу с помощью AI! 🤖
        ''')
    else:
        bot.reply_to(message, '''
📋 Команды:
/start - начать
/help - помощь
/info - информация

Просто пиши мне что угодно и я отвечу с помощью AI! 🤖
        ''')

# Команда /info
@bot.message_handler(commands=['info'])
def info(message):
    bot.reply_to(message, 'Я бот, который работает 24/7 и отвечает всем! 🤖')

# Ответы на текст
@bot.message_handler(func=lambda message: True)
def echo_all(message):
    text = message.text
    text_lower = text.lower()
    chat_id = message.chat.id
    chat_type = message.chat.type
    
    # Проверяем команду включения/выключения
    if text_lower == 'botauto':
        if chat_id not in bot_active or not bot_active[chat_id]:
            bot_active[chat_id] = True
            bot.reply_to(message, '✅ Готов! Теперь отвечаю на все сообщения.')
        else:
            bot_active[chat_id] = False
            bot.reply_to(message, '⏸️ Выключен. Напиши "BotAuto" чтобы включить.')
        return
    
    # В группах работаем только если бот включен
    if chat_type in ['group', 'supergroup']:
        if chat_id not in bot_active or not bot_active[chat_id]:
            return  # Бот выключен - игнорируем
        
        # Бот включен - отвечаем на всё
        bot.send_chat_action(chat_id, 'typing')
        ai_response = ask_ai(text)
        bot.reply_to(message, f'🤖 {ai_response}')
    
    # В личке отвечаем всегда
    else:
        if 'привет' in text_lower or 'здравствуй' in text_lower or 'hi' in text_lower:
            bot.reply_to(message, f'Привет, {message.from_user.first_name}! 👋')
        
        elif 'как дела' in text_lower or 'как ты' in text_lower:
            bot.reply_to(message, 'Отлично! Работаю 24/7! 😎 А у тебя как?')
        
        elif 'пока' in text_lower or 'bye' in text_lower:
            bot.reply_to(message, 'Пока! Возвращайся! 👋')
        
        elif 'спасибо' in text_lower or 'thanks' in text_lower:
            bot.reply_to(message, 'Пожалуйста! 😊')
        
        else:
            # Отправляем любой вопрос в AI
            bot.send_chat_action(chat_id, 'typing')
            ai_response = ask_ai(text)
            bot.reply_to(message, ai_response)

# Запуск бота
print('Бот запущен и работает!')
bot.infinity_polling()
