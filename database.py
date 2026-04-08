import random
import string
from sqlite3 import Error, connect

DB_PATH = "avto_repair_shop.db"
MAX_DISCOUNT = 10.0           # Maksimal chegirma foizi
DISCOUNT_PER_REFERRAL = 0.5  # Har bir taklif uchun chegirma


def _conn():
    return connect(DB_PATH)


def _gen_code():
    """8 belgili unikal referal kodi generatsiya qiladi."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))


# ──────────────────────────────────────────────
#  FOYDALANUVCHILAR
# ──────────────────────────────────────────────

def Users(user_id: int, name: str, username: str):
    """
    Yangi foydalanuvchini saqlaydi.
    Agar user_id allaqachon mavjud bo'lsa — Exception ko'taradi
    (start handler yangi/qaytuvchi foydalanuvchini shu orqali ajratadi).
    """
    con = _conn()
    try:
        cursor = con.cursor()
        while True:
            code = _gen_code()
            cursor.execute("SELECT 1 FROM users WHERE referral_code=?", (code,))
            if not cursor.fetchone():
                break
        cursor.execute(
            "INSERT INTO users(user_id, name, username, discount, referral_code) "
            "VALUES(?, ?, ?, 0.0, ?)",
            (user_id, name, username, code)
        )
        con.commit()
        return code
    finally:
        con.close()


def GetUser(user_id: int):
    """(id, user_id, name, username, discount, referral_code) qaytaradi."""
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
        return cursor.fetchone()
    except Exception as e:
        print("GetUser error:", e)
        return None
    finally:
        con.close()


def GetUserByCode(code: str):
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute("SELECT * FROM users WHERE referral_code=?", (code,))
        return cursor.fetchone()
    except Exception as e:
        print("GetUserByCode error:", e)
        return None
    finally:
        con.close()


def GetUsersCount() -> int:
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        return cursor.fetchone()[0]
    except Exception:
        return 0
    finally:
        con.close()


# ──────────────────────────────────────────────
#  REFERAL
# ──────────────────────────────────────────────

def IsAlreadyReferred(referred_id: int) -> bool:
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute("SELECT 1 FROM referrals WHERE referred_id=?", (referred_id,))
        return cursor.fetchone() is not None
    except Exception:
        return False
    finally:
        con.close()


def AddReferral(referrer_id: int, referred_id: int):
    """
    Referal qo'shadi va referrerga +0.5% chegirma beradi.
    Qaytadi: (yangi_chegirma: float, jami_taklif: int)  yoki  None.
    """
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO referrals(referrer_id, referred_id) VALUES(?,?)",
            (referrer_id, referred_id)
        )
        if cursor.rowcount == 0:
            return None

        cursor.execute("SELECT discount FROM users WHERE user_id=?", (referrer_id,))
        row = cursor.fetchone()
        if not row:
            return None

        new_disc = min((row[0] or 0.0) + DISCOUNT_PER_REFERRAL, MAX_DISCOUNT)
        cursor.execute(
            "UPDATE users SET discount=? WHERE user_id=?",
            (new_disc, referrer_id)
        )
        cursor.execute(
            "SELECT COUNT(*) FROM referrals WHERE referrer_id=?", (referrer_id,)
        )
        count = cursor.fetchone()[0]
        con.commit()
        return new_disc, count
    except Exception as e:
        print("AddReferral error:", e)
        return None
    finally:
        con.close()


def GetReferralStats(user_id: int) -> dict:
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute(
            "SELECT referral_code, discount FROM users WHERE user_id=?", (user_id,)
        )
        row = cursor.fetchone()
        code     = row[0] if row else None
        discount = row[1] if row else 0.0
        cursor.execute(
            "SELECT COUNT(*) FROM referrals WHERE referrer_id=?", (user_id,)
        )
        count = cursor.fetchone()[0]
        return {"code": code, "discount": discount, "count": count}
    except Exception as e:
        print("GetReferralStats error:", e)
        return {"code": None, "discount": 0.0, "count": 0}
    finally:
        con.close()


# ──────────────────────────────────────────────
#  KATALOG
# ──────────────────────────────────────────────

def Cars():
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute("SELECT * FROM car_repairing")
        return cursor.fetchall()
    except Exception as e:
        print("Cars error:", e)
        return []
    finally:
        con.close()


def CarRepairman():
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute("SELECT * FROM car_repairman")
        return cursor.fetchall()
    except Exception as e:
        print("CarRepairman error:", e)
        return []
    finally:
        con.close()


def TypesOfServices():
    con = _conn()
    try:
        cursor = con.cursor()
        cursor.execute("SELECT * FROM types_of_services")
        return cursor.fetchall()
    except Exception as e:
        print("TypesOfServices error:", e)
        return []
    finally:
        con.close()
