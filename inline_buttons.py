import urllib.parse
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


# ══════════════════════════════════════════════
#  ASOSIY MENYU
# ══════════════════════════════════════════════
mashina_tamirlash_turlari = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🛠 Tamirlangan mashinalar",
                callback_data="Tamirlangan mashinalar_1",
            ),
            InlineKeyboardButton(
                text="💬 Ustaxonamiz haqida",
                callback_data="Ustaxonamiz haqida"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📝 Usta haqida malumot",
                callback_data="Usta haqida malumot_1"
            ),
            InlineKeyboardButton(
                text="📞 Ustaga murojaat qilish",
                callback_data="Ustaga murojaat qilish"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🛠 Ustaxonamizdagi xizmat turlari",
                callback_data="Ustaxonamizdagi xizmat turlari_1",
            ),
        ],
        [
            InlineKeyboardButton(
                text="🎁 Referal tizimim",
                callback_data="referal_menu"
            ),
        ],
    ]
)


# ══════════════════════════════════════════════
#  PAGINATSIYA  —  faqat tugmalar o'zgaradi,
#  xabar qayta yuborilmaydi (edit_media ishlatiladi)
# ══════════════════════════════════════════════
def pagination_keyboard(prefix: str, page: int, total: int) -> InlineKeyboardMarkup:
    nav = []

    if page > 1:
        nav.append(InlineKeyboardButton(
            text="⬅️ Oldingi",
            callback_data=f"{prefix}_{page - 1}"
        ))

    nav.append(InlineKeyboardButton(
        text=f"📄 {page} / {total}",
        callback_data="page_info"
    ))

    if page < total:
        nav.append(InlineKeyboardButton(
            text="Keyingi ➡️",
            callback_data=f"{prefix}_{page + 1}"
        ))

    return InlineKeyboardMarkup(inline_keyboard=[
        nav,
        [InlineKeyboardButton(text="🏠 Asosiy menyu", callback_data="asosiy_menyu")],
    ])


# ══════════════════════════════════════════════
#  REFERAL MENYU TUGMALARI
# ══════════════════════════════════════════════
def referral_keyboard(bot_username: str, ref_code: str) -> InlineKeyboardMarkup:
    share_text = (
        f"🚗 Mashina ustaxonasiga xush kelibsiz!\n"
        f"Botda ustaxona xizmatlarini ko'ring.\n"
        f"📌 Referal kodam: {ref_code}"
    )
    link      = f"https://t.me/{bot_username}?start={ref_code}"
    share_url = (
        f"https://t.me/share/url?"
        f"url={urllib.parse.quote(link)}&"
        f"text={urllib.parse.quote(share_text)}"
    )
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 Do'stlarga ulashish", url=share_url)],
        [InlineKeyboardButton(text="🔗 Havolani ko'rish",   callback_data="ref_show_link")],
        [InlineKeyboardButton(text="🏠 Asosiy menyu",       callback_data="asosiy_menyu")],
    ])
