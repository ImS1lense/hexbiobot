import telebot
from telebot import types
import random

# Токен бота (замените на ваш токен от @BotFather)
BOT_TOKEN = "7916414460:AAETN_SRzcIcrAJz2TFFpKrCd9l--Fofd8Q"

# Создаем экземпляр бота
bot = telebot.TeleBot(BOT_TOKEN)

CREATOR_INFO = {
    "name": "🔮 Hexmourne",
    "description": "Филантроп | Бизнесмен | Надел новенький ремень",
    "youtube": "https://youtube.com/@Hexmourne",  # Замените на свою ссылку
    "tiktok": "https://tiktok.com/@h3xmourne",    # Замените на свою ссылку
    "discord": "https://discord.gg/hexmourne",    # Замените на свою ссылку
    "steam": "https://steamcommunity.com/id/Hexmourne",  # Замените на свою ссылку
    "telegram_channel": "https://t.me/@hexmourneTyT", # Замените на свою ссылку
    "telegram_profile": "https://t.me/@Hexmourne"         # Замените на свою ссылку
}

# Обработчик команды /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = f"""
✨ *Добро пожаловать в мою будку!* ✨

*Я — {CREATOR_INFO["name"]}*
{CREATOR_INFO["description"]}

🌀 *Обо мне:*
• 🎬 Создаю уникальный контент
• 💻 Программирую и создаю ботов
• 🎮 Стримлю игры и программирование
• 📚 Делюсь знаниями и вдохновением

*Выбери раздел ниже или напиши /links для всех моих социальных сетей!*
    """
    
    # Создаем клавиатуру (без Таро, Руны и Цитаты)
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton('🔮 Обо мне')
    btn2 = types.KeyboardButton('📱 Соцсети')
    btn3 = types.KeyboardButton('🎮 Гейминг')
    markup.add(btn1, btn2, btn3)
    
    bot.send_message(message.chat.id, welcome_text, 
                     parse_mode='Markdown', reply_markup=markup)

# Обработчик команды /links
@bot.message_handler(commands=['links'])
def send_links(message):
    links_text = f"""
📱 *Мои социальные сети и проекты:*

*{CREATOR_INFO["name"]}*

🎬 *YouTube* - видео, стримы, контент
{CREATOR_INFO["youtube"]}

📱 *TikTok* - короткие видео и магия
{CREATOR_INFO["tiktok"]}

💬 *Discord* - сообщество и общение
{CREATOR_INFO["discord"]}

🎮 *Steam* - игровая активность и друзья
{CREATOR_INFO["steam"]}

📢 *Telegram Channel* - новости и анонсы
{CREATOR_INFO["telegram_channel"]}

👁️ *Личный Telegram* - связь со мной
{CREATOR_INFO["telegram_profile"]}

*Подписывайся и присоединяйся к магии!* ✨
    """
    
    # Создаем инлайн-кнопки с ссылками
    markup = types.InlineKeyboardMarkup()
    btn_yt = types.InlineKeyboardButton('🎬 YouTube', url=CREATOR_INFO["youtube"])
    btn_tt = types.InlineKeyboardButton('📱 TikTok', url=CREATOR_INFO["tiktok"])
    btn_dc = types.InlineKeyboardButton('💬 Discord', url=CREATOR_INFO["discord"])
    btn_st = types.InlineKeyboardButton('🎮 Steam', url=CREATOR_INFO["steam"])
    btn_tg_ch = types.InlineKeyboardButton('📢 Telegram Channel', url=CREATOR_INFO["telegram_channel"])
    btn_tg_me = types.InlineKeyboardButton('👁️ Личный TG', url=CREATOR_INFO["telegram_profile"])
    
    markup.row(btn_yt, btn_tt)
    markup.row(btn_dc, btn_st)
    markup.row(btn_tg_ch)
    markup.row(btn_tg_me)
    
    bot.send_message(message.chat.id, links_text, 
                     parse_mode='Markdown', reply_markup=markup)

# Обработчик команды /about
@bot.message_handler(commands=['about'])
def send_about(message):
    about_text = f"""
👁️ *Подробнее обо мне - {CREATOR_INFO["name"]}*

*{CREATOR_INFO["description"]}*

🌀 *Моя деятельность:*
• 🎬 *Контент-создание* - YouTube и TikTok
• 💻 *Программирование* - боты и автоматизация  
• 🎮 *Гейминг* - стримы и игровые проекты
• 📚 *Обучение* - делюсь знаниями с сообществом

*Напиши /links чтобы найти меня в соцсетях!*
    """
    bot.send_message(message.chat.id, about_text, parse_mode='Markdown')

@bot.message_handler(commands=['gaming'])
def send_gaming(message):
    gaming_text = f"""
🎮 *Гейминг с Hexmourne*

*Любимые игры и проекты:*
• 🧙‍♂️ RPG и игры с глубоким сюжетом
• 🔮 Мистические и хоррор проекты
• 💫 Инди-игры с уникальной атмосферой

*Присоединяйся к моим игровым сессиям!*

*Мой Steam:* {CREATOR_INFO["steam"]}

*Стримы и геймплеи смотрю в:* {CREATOR_INFO["youtube"]}

*Давай играть вместе! 🎲*
    """
    
    markup = types.InlineKeyboardMarkup()
    btn_steam = types.InlineKeyboardButton('🎮 Steam', url=CREATOR_INFO["steam"])
    btn_yt = types.InlineKeyboardButton('🎬 YouTube', url=CREATOR_INFO["youtube"])
    markup.row(btn_steam, btn_yt)
    
    bot.send_message(message.chat.id, gaming_text, 
                     parse_mode='Markdown', reply_markup=markup)

# Обработчик текстовых сообщений (кнопки)
@bot.message_handler(content_types=['text'])
def handle_text(message):
    if message.text == '🔮 Обо мне':
        send_about(message)
    elif message.text == '📱 Соцсети':
        send_links(message)
    elif message.text == '🎮 Гейминг':
        send_gaming(message)
    else:
        bot.send_message(message.chat.id, 
                        "🔮 *Используй кнопки или команды:*\n/start - главное меню\n/links - все мои соцсети\n/about - обо мне", 
                        parse_mode='Markdown')

# Запуск бота
if __name__ == '__main__':
    print("🔮 Бот Hexmourne запущен!")
    print("🎮 Теперь с личными ссылками и соцсетями!")
    print("📱 Не забудьте заменить ссылки в коде на свои!")
    bot.infinity_polling()
