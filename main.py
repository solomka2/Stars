import asyncio
import re
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message

# Твой токен
TOKEN = "8780651140:AAG5rAPOOhm8d4STf87gHwO4_RyIhasgxyA"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Регулярные выражения для поиска триггеров
TRIGGERS = [
    # Premium
    r"(премиум|premium|подписк|хочу premium)",
    # Приватный канал
    r"(канал|channel|приватн|хочу в канал)",
    # Алмазы
    r"(\d+)\s*алмаз|купить алмазы|сколько стоят алмазы",
    # Категории
    r"(детск|школьниц|хентай|teen|preteen|общий пак)",
    # Общие фразы
    r"(купить|хочу купить|сколько стоит|цена|оплатить)"
]

# Доступные номиналы подарков в Telegram
GIFT_DENOMINATIONS = [100, 50, 25, 15]

def calculate_gifts(stars: int) -> str:
    """Рассчитывает комбинацию подарков для набора нужной суммы звёзд."""
    if stars <= 0:
        return "любыми подарками"
        
    remaining = stars
    gifts_list = []
    
    # Считаем крупные подарки
    for gift in GIFT_DENOMINATIONS:
        count = remaining // gift
        if count > 0:
            gifts_list.append(f"{count} шт. по {gift}🌟")
            remaining %= gift
            
    # Если остался остаток, который нельзя собрать ровно (например, меньше 15)
    if remaining > 0:
        gifts_list.append(f"и ещё {remaining}🌟 любым мелким подарком")
        
    return " + ".join(gifts_list)

async def delayed_answer(message: Message, gifts_str: str):
    """Асинхронная задержка ответа на 20 секунд."""
    await asyncio.sleep(20)
    text = (
        f"Здравствуйте, можете оплачивать подарками ({gifts_str}), "
        f"выдам сразу после оплаты ПОНЯЛ, ДЕЛАЮ!"
    )
    await message.answer(text)

@dp.message(F.text)
async def handle_buyer_messages(message: Message):
    text_lower = message.text.lower()
    
    # Проверяем, совпадает ли сообщение с нашими триггерами
    is_trigger = any(re.search(pattern, text_lower) for pattern in TRIGGERS)
    
    if is_trigger:
        # Ищем количество звёзд в тексте (например, из фразы "за 150 звёзд" или "за 50 звёзд")
        stars_match = re.search(r"(\d+)\s*(зв|звезд|звёзд|🌟)", text_lower)
        
        if stars_match:
            stars_amount = int(stars_match.group(1))
        else:
            # Если юзер просто написал "хочу купить", ставим базовое значение или 0
            stars_amount = 0 
            
        # Формируем строку с комбинацией подарков
        gifts_str = calculate_gifts(stars_amount)
        
        # Запускаем фоновую задачу, чтобы бот не зависал во время 20-секундного сна
        asyncio.create_task(delayed_answer(message, gifts_str))

async def main():
    print("Бот успешно запущен и следит за чатом...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())