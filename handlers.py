from telegram import Update
from telegram.ext import ContextTypes
from telegram import ReplyKeyboardMarkup, KeyboardButton
from utils import get_user_info
from utils import get_avatar
from utils import get_cat
from utils import get_age_prediction
from utils import get_weather

async def say_hi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_info = get_user_info(update)
        text = update.message.text 

        if text == 'Сгенери аватар': 
            await context.bot.send_photo(chat_id=user_info[0], photo=user_info[3]) 
        elif text == 'Мой ID': 
            await context.bot.send_message(chat_id=user_info[0], text=f'Твой ID: {user_info[4]}')
        elif text == 'Погода сегодня': 
            await request_location(update, context)  
        elif text == 'Фото котика':
            await get_cat(update, context)   
        elif text == 'Сгенери аватар 2': 
            await get_avatar(update, context)    
        elif text == 'Мой возраст по имени': 
            await get_age_prediction(update, context)          
        else: 
            await context.bot.send_message(chat_id=user_info[0], text=f'{user_info[1]}, как твои дела?')
    except Exception as e:
        await context.bot.send_message(chat_id=update.effective_chat.id, text=f"Ошибка в обработке команды: {e}")


async def wake_up(update: Update, context: ContextTypes.DEFAULT_TYPE): 
    user_info = get_user_info(update) 
    button = ReplyKeyboardMarkup([ 
        ['Фото котика', 'Сгенери аватар'], 
        ['Мой ID', 'Мой возраст по имени'], 
        ['Погода сегодня'],
        ['Сгенери аватар 2'] 
        ], resize_keyboard=True) 
    await context.bot.send_message( 
        chat_id=user_info[0], 
        text=f'Привет {user_info[2]}, спасибо, что присоединился!', 
            reply_markup=button) # Добавим кнопку в содержимое отправляемого сообщения
    

# Запрос геолокации 
async def request_location(update: Update, context: ContextTypes.DEFAULT_TYPE): 
    user_info = get_user_info(update) 
    location_keyboard = ReplyKeyboardMarkup( 
        # request_location - параметр, который делает кнопку запросом геолокации (а не просто текстовой). 
        [[KeyboardButton('Отправить координаты 📍', request_location=True)]], 
        resize_keyboard=True, # Telegram уменьшит клавиатуру до подходящего размера 
        one_time_keyboard=True # клавиатура автоматически исчезнет после одного нажатия 
        ) 
    await context.bot.send_message(chat_id=user_info[0], text='Пожалуйста, поделитесь своей геолокацией:', reply_markup=location_keyboard )


 # Обработка полученной геолокации 
async def handle_location(update: Update, context: ContextTypes.DEFAULT_TYPE):  
    try:
        location = update.message.location
        if location:
            latitude = location.latitude
            longitude = location.longitude
        else:
            # если геолокация не пришла — по умолчанию Москва
            latitude = 55.75222
            longitude = 37.61556
        context.user_data['location'] = (latitude, longitude)
        weather_report = await get_weather(latitude, longitude) 
        await update.message.reply_text(weather_report) 
    
    except Exception as e:
        await update.message.reply_text('Ошибка при обработке геолокации.')
    
    
    main_menu = ReplyKeyboardMarkup([ 
        ['Фото котика', 'Сгенери аватар'], 
        ['Мой ID', 'Мой IP'], 
        ['Погода сегодня'] ], 
        resize_keyboard=True) 
    await update.message.reply_text('👌', reply_markup=main_menu) # здесь обязательно должен быть текст. Пустая строка вызывает ошибку 
