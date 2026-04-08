from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import usta_info

contact_router = Router()


@contact_router.callback_query(F.data == "Ustaga murojaat qilish")
async def ShareContact(call: CallbackQuery):
    await call.answer()

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💬 Telegram orqali yozish",
                    url=f"https://t.me/{usta_info['usta username'].replace('@', '')}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🏠 Asosiy menyu",
                    callback_data="asosiy_menyu"
                )
            ],
        ]
    )

    text = (
        f"👨‍🔧 <b>Usta:</b> {usta_info['usta ismi']}\n"
        f"📞 <b>Telefon:</b> {usta_info['usta telefon raqami']}\n\n"
        f"Quyidagi tugma orqali usta bilan bog'laning 👇"
    )
    await call.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
