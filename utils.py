
import aiohttp
from telegram import Update
from telegram.ext import ContextTypes
import os


# Кнопка "Фото котика"
async def get_cat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    url = "https://api.thecatapi.com/v1/images/search?breed_ids=beng"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status != 200:
                    raise Exception(f"Ошибка API котиков: {response.status}")
                data = await response.json()
                cat_url = data[0].get('url')
                if not cat_url:
                    raise KeyError("Картинка не найдена в ответе API")

        await context.bot.send_photo(
            chat_id=update.effective_chat.id,
            photo=cat_url,
            caption=f"Лови котика, {user.first_name}! 🐈"
        )
    except Exception as e:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"😿 Ошибка при загрузке котика: {e}"
        )


#кот-аватар
async def get_avatar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    try:
        seed = f"{user.first_name}_{user.id}"
        url_cat = f"https://robohash.org/{seed}?set=set4&size=300x300"

        await context.bot.send_photo(
            chat_id=update.effective_chat.id,
            photo=url_cat,
            caption=f"Вот твой кот-аватар, {user.first_name}! 🐈"
        )
    except Exception as e:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"Не удалось сгенерировать аватар: {e}"
        )



# Предсказание возраста
async def get_age_prediction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    name_to_check = user.first_name

    try:
        async with aiohttp.ClientSession() as session:
            url = f"https://api.agify.io/?name={name_to_check}"
            async with session.get(url) as response:
                if response.status != 200:
                    raise Exception(f"Ошибка API Agify: {response.status}")
                data = await response.json()
                age = data.get("age")
    except Exception as e:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"Ошибка при прогнозе возраста: {e}"
        )
        return

    if age is None:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"{user.first_name}, к сожалению, данных по твоему имени нет 😔"
        )
    else:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"{user.first_name}, по статистике для имени «{name_to_check}» твой предполагаемый возраст: {age} лет 🎲"
        )



# Извлекаем chat_id и разные параметры пользователя 
def get_user_info(update: Update):
    chat_id = update.effective_chat.id
    user = update.effective_user  # объект пользователя
    user_id = user.id # Получить ID написавшего сообщение 
    message = update.effective_message 
    timestamp = int(message.date.timestamp()) # Переводим дату сообщения с целое число
    first_name = user.first_name or ''   # имя
    last_name = user.last_name or ''     # фамилия
    # username = user.username or ''       # username (может быть None)
    user_id = user.id                    # уникальный ID в Telegram
    full_name = f'{first_name} {last_name}'.strip() 
    ava_str = f'{user.username}{timestamp}'.strip() # собираем рандомный набор символов 
    ava_url = f'https://robohash.org/{ava_str}?set=set2' # собираем ссылку на получение аватара 
    return chat_id, first_name, full_name, ava_url, user_id
    # return chat_id, first_name, full_name, username, user_id

    # Получение данных о погоде и формирование ответа пользователю 
async def get_weather(lat: float, lon: float) -> str: 
    token_weather = os.getenv('TOKEN_WEATHER')
    url = f'https://api.openweathermap.org/data/2.5/weather?APPID={token_weather}&lang=ru&units=metric&lat={lat}&lon={lon}' 
    try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status != 200:
                        return 'Ошибка при получении данных о погоде'
                    data = await resp.json()
    except aiohttp.ClientError:
        return 'Сетевая ошибка при подключении к серверу погоды'
    except Exception:
        return 'Не удалось получить данные о погоде'

    try:
        city = data.get('name', 'Неизвестное место') # Получаем название name. Если ключа нет, подставим "Неизвестное место". 
        weather = data['weather'][0]['description'] #'weather' - это список. Мы берем 1-ый элемент списка и извлекаем описание погоды 'description' 
        temp = data['main']['temp'] # температуа воздуха сейчас 
        feels_like = data['main']['feels_like'] # температура по ощущениям 
        wind_speed = data['wind']['speed'] # скорость ветра
        #Формируем рекомендации в зависимости от скорости ветра 
        if wind_speed < 5: wind_recom = '🌤 Погода хорошая, ветра почти нет' 
        elif wind_speed < 10: wind_recom = '🌫 На улице ветрено, оденьтесь чуть теплее' 
        elif wind_speed < 20: wind_recom = '🌬 Ветер очень сильный, будьте осторожны, выходя из дома' 
        else: wind_recom = '🌪 На улице шторм, на улицу лучше не выходить' 
        # Собираем ответ для пользователя 
        return ( f'Сейчас в {city} {weather}\n' f'🌡 Температура: {temp}°C (ощущается как {feels_like}°C)\n' f'💨 Ветер: {wind_speed} м/с\n' f'{wind_recom}' ) 

    except (KeyError, IndexError):
        return 'Ошибка при обработке данных о погоде'
    


async def send_ava(update: Update, context: ContextTypes.DEFAULT_TYPE): 
    user_info = get_user_info(update) 
    await context.bot.send_photo(chat_id=user_info[0], photo=user_info[3])

# Новая команда /myid
async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = get_user_info(update)
    await context.bot.send_message(
        chat_id=user_info[0],
        text=f'Твой уникальный ID в Telegram: {user_info[4]}'
    )