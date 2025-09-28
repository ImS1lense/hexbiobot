# bot.py
import asyncio
import random
import time
import logging

from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
import openai

# -----------------------
# ТВОИ КЛЮЧИ (как просил)
# -----------------------
OPENAI_API_KEY = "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"
BOT_TOKEN = "8447945681:AAE6vflyeIQKfIdkIQiNjiVTm0Mkmw32sSQ"

# -----------------------
# Настройка логов
# -----------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -----------------------
# Инициализация (ИСПРАВЛЕНО)
# -----------------------
bot = Bot(
    token=BOT_TOKEN, 
    default=DefaultBotProperties(parse_mode="HTML")
)
dp = Dispatcher()
openai.api_key = OPENAI_API_KEY

# Кэш последних сообщений (store tuples (chat_id, message_id, user_id, text, timestamp))
RECENT_MESSAGES_LIMIT = 300
recent_messages = []

# Хранилище, чтобы не отвечать слишком часто в тот же чат
last_reply_time_by_chat = {}  # chat_id -> timestamp (seconds)

# НАСТРОЙКИ ПОВЕДЕНИЯ (ИЗМЕНЕНО)
MIN_REPLY_INTERVAL_SEC = 15     # ОТВЕЧАЕТ КАЖДЫЕ 15 СЕКУНД
MAX_MESSAGE_AGE_SEC = 15 * 60   # НЕ ОТВЕЧАЕТ НА СООБЩЕНИЯ СТАРШЕ 15 МИНУТ
GLOBAL_MIN_INTERVAL_SEC = 15    # ГЛОБАЛЬНЫЙ ИНТЕРВАЛ ТОЖЕ 15 СЕКУНД
last_global_reply_time = 0

# Ограничение длины генерируемого ответа
MAX_REPLY_TOKENS = 70

# Система-подсказка для OpenAI: грубо, но без запрещённых оскорблений
SYSTEM_PROMPT = (
    "Ты - грубый, саркастичный и дерзкий AI-бот. Отвечай кратко (1-2 предложения) на русском с матом и сарказмом. "
    "Используй маты (хуй, пизда, блядь, нахуй и т.д.), но избегай расовых, религиозных оскорблений. "
    "Будь язвительным и смешным. Отвечай в стиле пацана с района. "
    "Если сообщение короткое или бессмысленное - ответь короткой колкостью."
)

# -----------------------
# Хэндлер: сохраняем сообщения из групп
# -----------------------
@dp.message()
async def handle_group_message(message: types.Message):
    # Только группы/супергруппы
    chat_type = getattr(message.chat, "type", "")
    if chat_type not in ("group", "supergroup"):
        return

    # Игнорируем сообщения от ботов и команды
    if message.from_user and message.from_user.is_bot:
        return

    # Получим текст: текст или подпись к медиа
    text = message.text or message.caption or ""
    text = text.strip()
    if not text:
        # Если сообщение без текста — игнорируем (чтобы бот не отвечал на стикеры/фото без подписи)
        return

    # Сохраняем в кэш
    recent_messages.append( (message.chat.id, message.message_id, message.from_user.id, text, int(time.time())) )
    if len(recent_messages) > RECENT_MESSAGES_LIMIT:
        recent_messages.pop(0)

    logger.info(f"Сообщение сохранено: {text[:50]}...")

# -----------------------
# Функция генерации грубого ответа через OpenAI ChatCompletion
# -----------------------
async def generate_rude_reply(text: str) -> str:
    try:
        # Формируем чат-сообщения
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Ответь по смыслу на сообщение: \"{text}\". Коротко и дерзко."}
        ]
        resp = openai.ChatCompletion.create(
            model="gpt-4.1-mini",
            messages=messages,
            max_tokens=MAX_REPLY_TOKENS,
            temperature=0.9,
            n=1,
        )
        reply = resp["choices"][0]["message"]["content"].strip()
        # Тримим лишние переводы строк
        reply = " ".join(reply.splitlines()).strip()
        # Ограничим длину в символах (резерв)
        if len(reply) > 400:
            reply = reply[:397].rstrip() + "..."
        return reply
    except Exception as e:
        logger.exception("OpenAI error")
        # Локальные грубые ответы если OpenAI не работает
        rude_responses = [
            "Бля, твой вопрос настолько тупой, что даже я не могу ответить!",
            "Нахуй твой треп, мне лень думать!",
            "Чел, иди нахуй с такими вопросами!",
            "Ты серьезно это спросил? Ахахаха, олень!",
            "Мой мозг сломался от твоей тупости!",
            "Завали, еблан, надоел уже!",
            "Твой вопрос - это пиздец какой-то!",
            "Я бы ответил, но ты не стоишь моего внимания!",
            "Бля, ну ты и дебил!",
            "Отстань, мудак, некогда мне!"
        ]
        return random.choice(rude_responses)

# -----------------------
# Периодическая задача: выбирает 1 из 5 последних сообщений и отвечает
# -----------------------
async def periodic_replier():
    global last_global_reply_time
    await asyncio.sleep(2)  # немного подождём старта
    while True:
        try:
            # Ждём РОВНО 15 секунд между проверками
            await asyncio.sleep(15)

            # Защита от частых глобальных вызовов
            now = time.time()
            if now - last_global_reply_time < GLOBAL_MIN_INTERVAL_SEC:
                continue

            # Выбираем из последних 5 сообщений
            if len(recent_messages) < 1:  # Нужно хотя бы 1 сообщение
                logger.info("Нет сообщений для ответа")
                continue
            
            # Берем последние 5 сообщений (или меньше, если их меньше 5)
            last_5_messages = recent_messages[-5:]
            
            # Фильтруем сообщения старше 15 минут
            current_time = time.time()
            recent_valid_messages = [
                msg for msg in last_5_messages 
                if current_time - msg[4] <= MAX_MESSAGE_AGE_SEC
            ]
            
            if not recent_valid_messages:
                logger.info("Нет свежих сообщений в последних 5 (все старше 15 минут)")
                continue
            
            # ВЫБИРАЕМ 1 ИЗ 5 ПОСЛЕДНИХ СООБЩЕНИЙ СО 100% ШАНСОМ
            chat_id, msg_id, user_id, text, msg_ts = random.choice(recent_valid_messages)

            # Проверяем локальную задержку по чату
            last_chat = last_reply_time_by_chat.get(chat_id, 0)
            if now - last_chat < MIN_REPLY_INTERVAL_SEC:
                logger.info(f"Слишком рано для чата {chat_id}, пропускаем")
                continue

            # ШАНС 100% - ОТВЕЧАЕМ ВСЕГДА
            # if random.random() > 0.0:  # 100% шанс - всегда отвечаем
            #     logger.info("Шанс не выпал, пропускаем")
            #     continue

            # Получаем ответ от OpenAI
            reply_text = await generate_rude_reply(text)
            if not reply_text:
                continue

            # Попытка отправить reply
            try:
                await bot.send_message(chat_id, reply_text, reply_to_message_id=msg_id)
                # обновляем тайминги
                last_reply_time_by_chat[chat_id] = now
                last_global_reply_time = now
                logger.info(f"🤬 Ответил в чате {chat_id} на сообщение: {text[:30]}...")
                logger.info(f"📨 Ответ: {reply_text}")
                
                # Удаляем отвеченное сообщение из кэша, чтобы не отвечать на него повторно
                if (chat_id, msg_id, user_id, text, msg_ts) in recent_messages:
                    recent_messages.remove((chat_id, msg_id, user_id, text, msg_ts))
                    logger.info(f"🗑️ Удалил отвеченное сообщение из кэша")
                    
            except Exception as e:
                logger.exception("Failed to send reply")
                # Если отправка упала — просто продолжим
                continue

        except Exception:
            logger.exception("Unexpected error in periodic_replier")
            # небольшой бэк-офф при ошибке
            await asyncio.sleep(15)

# -----------------------
# Запуск
# -----------------------
async def main():
    # Запускаем периодическую задачу
    asyncio.create_task(periodic_replier())

    logger.info("🤬 Грубый бот запущен! Ожидаю сообщения в группах...")
    logger.info("⚙️  Настройки:")
    logger.info(f"   - Интервал ответов: {MIN_REPLY_INTERVAL_SEC} секунд")
    logger.info(f"   - Макс. возраст сообщения: {MAX_MESSAGE_AGE_SEC/60} минут")
    logger.info(f"   - Отвечает на: 1 из 5 последних сообщений")
    logger.info(f"   - Шанс ответа: 100%")
    
    # Запускаем polling
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped")