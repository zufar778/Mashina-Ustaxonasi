from aiogram import Router, F, Bot
from aiogram.types import (
    Message, CallbackQuery,
    InputMediaPhoto, InlineKeyboardMarkup, InlineKeyboardButton
)
from aiogram.filters import CommandStart, Command
from aiogram.exceptions import TelegramBadRequest

from config import Bot_token, admin_ids
from inline_buttons import (
    mashina_tamirlash_turlari,
    pagination_keyboard,
    referral_keyboard,
)
from database import (
    Users, GetUser, GetUserByCode, GetUsersCount,
    IsAlreadyReferred, AddReferral, GetReferralStats,
    Cars, CarRepairman, TypesOfServices,
)

car_user_router = Router()
_bot = Bot(token=Bot_token)   # admin / referrer xabar yuborish uchun


# ═══════════════════════════════════════════════════════
#  YORDAMCHI: xabarni o'zgartirish (yangi yubormaslik)
# ═══════════════════════════════════════════════════════
# Default rasm (agar bazadagi/berilgan rasm xato bo'lsa ishlatiladi)
DEFAULT_PHOTO = "https://img.philkotse.com/temp/2024/07/27/auto-repair-shop-location-1754-6b9c.webp"

async def _edit_media(call: CallbackQuery, photo: str, caption: str, kb: InlineKeyboardMarkup):
    """
    Agar xabar foto bo'lsa — faqat rasmni va matnni o'zgartiradi.
    Xato bo'lsa default rasmga qaytadi yoki matn xabar ko'rinishida yuboradi.
    """
    try:
        # Birinchi urinish: berilgan photo bilan
        if call.message.photo:
            await call.message.edit_media(
                media=InputMediaPhoto(
                    media=photo,
                    caption=caption,
                    parse_mode="HTML"
                ),
                reply_markup=kb,
            )
        else:
            await call.message.answer_photo(
                photo=photo, caption=caption,
                reply_markup=kb, parse_mode="HTML"
            )
    except TelegramBadRequest as e:
        err_msg = str(e).lower()
        if "message is not modified" in err_msg:
            return
        
        # Agar rasm xatosi bo'lsa (URL yoki file_id noto'g'ri)
        if "wrong file identifier" in err_msg or "media_empty" in err_msg or "wrong http url" in err_msg:
            print(f"Media error ({photo}): {e}. Falling back to default.")
            try:
                # Fallback: default rasm bilan
                await call.message.answer_photo(
                    photo=DEFAULT_PHOTO,
                    caption=f"{caption}\n\n<i>(Asl rasm yuklanmadi, default rasm ko'rsatilmoqda)</i>",
                    reply_markup=kb,
                    parse_mode="HTML"
                )
            except Exception as fallback_e:
                print(f"Fallback photo also failed: {fallback_e}")
                # Rasm umuman o'xshamasa - faqat matn
                await call.message.answer(caption, reply_markup=kb, parse_mode="HTML")
        else:
            # Boshqa BadRequest (masalan tugmalar xatosi) -> yangi xabar urinishi
            try:
                await call.message.answer_photo(photo=photo, caption=caption, reply_markup=kb, parse_mode="HTML")
            except:
                await call.message.answer(caption, reply_markup=kb, parse_mode="HTML")

    except Exception as e:
        print("_edit_media error:", e)
        try:
            await call.message.answer_photo(photo=photo, caption=caption, reply_markup=kb, parse_mode="HTML")
        except:
            await call.message.answer(caption, reply_markup=kb, parse_mode="HTML")


# ═══════════════════════════════════════════════════════
#  /start
# ═══════════════════════════════════════════════════════
@car_user_router.message(CommandStart())
async def start_bot(message: Message):
    uid      = message.from_user.id
    name     = message.from_user.first_name
    username = message.from_user.username or "username_yoq"

    # /start <ref_code> argumentini olish
    args     = message.text.split()
    ref_arg  = args[1].strip() if len(args) > 1 else None

    # ── Foydalanuvchini saqlashga urinish ──
    is_new = False
    try:
        Users(uid, name, username)   # Exception → allaqachon bor
        is_new = True
        caption = (
            f"👋 Assalomu aleykum, <b>{name}</b>!\n\n"
            f"🏪 <b>Ustaxonamizga xush kelibsiz!</b>\n\n"
            f"Bizning ustaxonamizda mashina tamirlashning bir nechta turlari mavjud.\n"
            f"Quyidagi tugmalardan birini tanlang 👇"
        )
        photo = (
            "https://media.istockphoto.com/id/134106730/photo/auto-fitment-center.jpg"
            "?s=612x612&w=0&k=20&c=w_QcUjs5pHec-B66NQgkQYluIG84MZVzYhJGdAj5m3Q="
        )
    except Exception:
        caption = (
            f"🎉 Qaytib kelganingizdan xursandmiz, <b>{name}</b>!\n\n"
            f"Quyidagi tugmalardan birini tanlang 👇"
        )
        photo = "https://img.philkotse.com/temp/2024/07/27/auto-repair-shop-location-1754-6b9c.webp"

    await message.answer_photo(
        photo=photo, caption=caption,
        reply_markup=mashina_tamirlash_turlari, parse_mode="HTML"
    )

    # ── Referal ishlov berish (faqat yangi foydalanuvchilarda) ──
    if is_new and ref_arg and not IsAlreadyReferred(uid):
        referrer = GetUserByCode(ref_arg)
        if referrer and referrer[1] != uid:
            result = AddReferral(referrer[1], uid)
            if result:
                new_disc, count = result

                # Referrerga xabar
                try:
                    await _bot.send_message(
                        chat_id=referrer[1],
                        text=(
                            f"🎉 <b>Yangi referal!</b>\n\n"
                            f"Do'stingiz <b>{name}</b> taklifikingiz orqali qo'shildi.\n\n"
                            f"📊 Jami taklif qilganlar: <b>{count} ta</b>\n"
                            f"💰 Sizning chegirmangiz: <b>{new_disc:.1f}%</b>\n\n"
                            f"<i>Har 1 taklif = +0.5% | Maksimal: 10%</i>"
                        ),
                        parse_mode="HTML"
                    )
                except Exception as e:
                    print("Referrer xabar xatosi:", e)

                # Adminga xabar
                referrer_row = GetUser(referrer[1])
                for aid in admin_ids:
                    try:
                        await _bot.send_message(
                            chat_id=aid,
                            text=(
                                f"📣 <b>Yangi referal ro'yxatga olindi!</b>\n"
                                f"{'─' * 30}\n"
                                f"👤 <b>Taklif qiluvchi:</b>\n"
                                f"   Ism: {referrer[2]}\n"
                                f"   Username: @{referrer[3] or '—'}\n"
                                f"   ID: <code>{referrer[1]}</code>\n\n"
                                f"🆕 <b>Yangi foydalanuvchi:</b>\n"
                                f"   Ism: {name}\n"
                                f"   Username: @{username}\n"
                                f"   ID: <code>{uid}</code>\n"
                                f"{'─' * 30}\n"
                                f"✅ Referrer chegirmasi: <b>{new_disc:.1f}%</b>\n"
                                f"📌 Jami taklif: <b>{count} ta</b>\n"
                                f"👥 Botdagi jami foydalanuvchi: <b>{GetUsersCount()}</b>"
                            ),
                            parse_mode="HTML"
                        )
                    except Exception as e:
                        print("Admin xabar xatosi:", e)


# ═══════════════════════════════════════════════════════
#  /help
# ═══════════════════════════════════════════════════════
@car_user_router.message(Command("help"))
async def HelpBot(message: Message):
    await message.answer(
        "ℹ️ <b>Bot haqida yordam</b>\n\n"
        "🔹 /start — Botni boshlash\n"
        "🔹 /help  — Yordam\n"
        "🔹 /referal — Referal tizimim\n\n"
        "Menyudagi tugmalardan foydalaning.",
        parse_mode="HTML"
    )


# ═══════════════════════════════════════════════════════
#  /referal buyruqi
# ═══════════════════════════════════════════════════════
@car_user_router.message(Command("referal"))
async def cmd_referal(message: Message):
    await _send_referal_card(message.from_user.id, message)


# ═══════════════════════════════════════════════════════
#  ASOSIY MENYU (callback)
# ═══════════════════════════════════════════════════════
@car_user_router.callback_query(F.data == "asosiy_menyu")
async def back_to_main_menu(call: CallbackQuery):
    await call.answer()
    await call.message.answer(
        "🏠 <b>Asosiy menyu</b>\n\nQuyidagi tugmalardan birini tanlang 👇",
        reply_markup=mashina_tamirlash_turlari,
        parse_mode="HTML"
    )


# ═══════════════════════════════════════════════════════
#  SAHIFA RAQAMI (hech narsa qilmaydi)
# ═══════════════════════════════════════════════════════
@car_user_router.callback_query(F.data == "page_info")
async def page_info(call: CallbackQuery):
    await call.answer("📄 Sahifa raqami", show_alert=False)


# ═══════════════════════════════════════════════════════
#  TAMIRLANGAN MASHINALAR
# ═══════════════════════════════════════════════════════
@car_user_router.callback_query(F.data.startswith("Tamirlangan mashinalar_"))
async def MainPart(call: CallbackQuery):
    await call.answer()
    data = Cars()
    if not data:
        await call.message.answer("❌ Hali hech qanday mashina mavjud emas.")
        return
    total = len(data)
    page  = max(1, min(int(call.data.split("_")[-1]), total))
    item  = data[page - 1]
    caption = (
        f"🚘 <b>Mashina nomi:</b> {item[1]}\n\n"
        f"📄 <b>Tavsifi:</b>\n{item[3]}\n\n"
        f"<i>Tracker, Onix, Jentra va Cobalt avtomobillari — "
        f"palirovka qilingan va qilinmagan variyantlar.</i>"
    )
    kb = pagination_keyboard("Tamirlangan mashinalar", page, total)
    await _edit_media(call, item[2], caption, kb)


# ═══════════════════════════════════════════════════════
#  USTAXONA HAQIDA
# ═══════════════════════════════════════════════════════
@car_user_router.callback_query(F.data == "Ustaxonamiz haqida")
async def AboutRepairingShop(call: CallbackQuery):
    await call.answer()
    caption = (
        "🏪 <b>Ustaxonamiz haqida</b>\n\n"
        "Bizning mashina ustaxonamizga xush kelibsiz!\n"
        "Biz asosan mashinaning <b>kuzov (tana)</b> qismini ta'mirlash bilan shug'ullanamiz:\n\n"
        "✅ Palirovka\n✅ Keramika\n✅ Kraska sepish\n✅ Shina tamirlash\n✅ Va boshqa xizmatlar\n\n"
        "📅 Ustaxonamiz <b>2020-yildan</b> buyon faoliyat yuritmoqda.\n"
        "👨‍🔧 Ustamiz: <b>Abdullayev Mashxurbek</b> — <b>10 yillik</b> tajriba."
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🏠 Asosiy menyu", callback_data="asosiy_menyu")
    ]])
    await _edit_media(
        call,
        "https://wl-img-prd.s3-accelerate.amazonaws.com/18afad5d-c308-4167-b74f-2f6c87cd85c4-h.jpeg",
        caption, kb
    )


# ═══════════════════════════════════════════════════════
#  USTA HAQIDA
# ═══════════════════════════════════════════════════════
@car_user_router.callback_query(F.data.startswith("Usta haqida malumot_"))
async def AboutCarRepairman(call: CallbackQuery):
    await call.answer()
    info = CarRepairman()
    if not info:
        await call.message.answer("❌ Usta haqida ma'lumot mavjud emas.")
        return
    total = len(info)
    page  = max(1, min(int(call.data.split("_")[-1]), total))
    i     = info[page - 1]
    text = (
        f"👨‍🔧 <b>Ismi:</b> {i[1]}\n"
        f"📞 <b>Telefon:</b> {i[3]}\n"
        f"💬 <b>Telegram:</b> {i[4]}\n\n"
        f"📝 <b>Haqida:</b>\n{i[5]}"
    )
    kb = pagination_keyboard("Usta haqida malumot", page, total)
    await _edit_media(call, i[2], text, kb)


# ═══════════════════════════════════════════════════════
#  XIZMAT TURLARI
# ═══════════════════════════════════════════════════════
@car_user_router.callback_query(F.data.startswith("Ustaxonamizdagi xizmat turlari_"))
async def TypesOfServices1(call: CallbackQuery):
    await call.answer()
    data = TypesOfServices()
    if not data:
        await call.message.answer("❌ Xizmat turlari haqida ma'lumot mavjud emas.")
        return
    
    total = len(data)
    page  = max(1, min(int(call.data.split("_")[-1]), total))
    z     = data[page - 1]
    
    # ── Chegirmaga qarab narxni hisoblash ──
    stats    = GetReferralStats(call.from_user.id)
    discount = stats["discount"]
    orig_price = z[3]
    final_price = orig_price * (1 - discount / 100)
    
    if discount > 0:
        price_info = (
            f"💰 <b>Narxi:</b> <s>{orig_price} $</s> ➡ <b>{final_price:.1f} $</b>\n"
            f"🎁 <b>Sizning chegirmangiz:</b> {discount:.1f}%"
        )
    else:
        price_info = f"💰 <b>Narxi:</b> {orig_price} $"

    text = (
        f"🔧 <b>Servis nomi:</b> {z[1]}\n"
        f"{price_info}\n\n"
        f"📄 <b>Haqida:</b>\n{z[4]}"
    )
    kb = pagination_keyboard("Ustaxonamizdagi xizmat turlari", page, total)
    await _edit_media(call, z[2], text, kb)


# ═══════════════════════════════════════════════════════
#  REFERAL TIZIMI — menyu
# ═══════════════════════════════════════════════════════
@car_user_router.callback_query(F.data == "referal_menu")
async def referal_menu(call: CallbackQuery):
    await call.answer()
    await _send_referal_card(call.from_user.id, call)


@car_user_router.callback_query(F.data == "ref_show_link")
async def ref_show_link(call: CallbackQuery):
    await call.answer()
    user = GetUser(call.from_user.id)
    if not user or not user[5]:
        await call.message.answer("❌ Referal kodingiz topilmadi.")
        return
    bot_info = await _bot.get_me()
    link = f"https://t.me/{bot_info.username}?start={user[5]}"
    await call.message.answer(
        f"🔗 <b>Sizning referal havolangiz:</b>\n\n"
        f"<code>{link}</code>\n\n"
        f"<i>Nusxalab do'stlaringizga yuboring!</i>",
        parse_mode="HTML"
    )


# ═══════════════════════════════════════════════════════
#  YORDAMCHI: referal karta yuborish
# ═══════════════════════════════════════════════════════
async def _send_referal_card(uid: int, event):
    """Message yoki CallbackQuery uchun referal ma'lumotlarini yuboradi."""
    stats    = GetReferralStats(uid)
    code     = stats["code"]
    discount = stats["discount"]
    count    = stats["count"]

    bot_info = await _bot.get_me()
    link     = f"https://t.me/{bot_info.username}?start={code}" if code else "—"

    remaining   = max(0.0, 10.0 - discount)
    need_more   = int(remaining / 0.5)
    bar_filled  = int(discount / 0.5)          # har 0.5% = 1 to'la katak
    bar_empty   = 20 - bar_filled
    progress    = "🟩" * bar_filled + "⬜" * bar_empty

    text = (
        f"🎁 <b>Referal tizimi</b>\n"
        f"{'─' * 32}\n\n"
        f"👤 Referal kodingiz: <code>{code or '—'}</code>\n\n"
        f"📊 <b>Chegirma holati:</b>\n"
        f"{progress}\n"
        f"💰 Joriy chegirma: <b>{discount:.1f}%</b>  /  Maksimal: <b>10%</b>\n\n"
        f"👥 Taklif qilganlar: <b>{count} ta</b>\n"
    )
    if discount < 10.0:
        text += f"➕ 10% ga yetish uchun yana <b>{need_more} kishi</b> taklif qiling\n"
    else:
        text += "✅ <b>Maksimal chegirmaga erishdingiz!</b>\n"

    text += (
        f"\n{'─' * 32}\n"
        f"🔗 Havola:\n<code>{link}</code>\n\n"
        f"<i>Do'stingiz bu havola orqali botga kirsa, "
        f"sizga avtomatik +0.5% chegirma qo'shiladi.</i>"
    )

    kb = referral_keyboard(bot_info.username, code or "")

    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=kb, parse_mode="HTML")
    else:
        await event.answer(text, reply_markup=kb, parse_mode="HTML")


# @car_user_router.message(F.photo)
# async def photo_handler(message: Message):
#     photo = message.photo[-1].file_id
#     print(photo)