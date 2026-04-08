import logging
import asyncio
from aiogram import Dispatcher, Bot
from config import Bot_token
from user import car_user_router
from admin import contact_router

logging.basicConfig(level=logging.INFO)

dp  = Dispatcher()
bot = Bot(token=Bot_token)

dp.include_router(car_user_router)
dp.include_router(contact_router)


async def main():
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as error:
        print(f"Bot to'xtadi: {error}")
