"""
accounts.py
ชั้น business logic ของระบบบัญชีผู้ใช้
ทำหน้าที่เชื่อม security.py (รหัสผ่าน) เข้ากับ storage.py (เก็บข้อมูล)
แยกออกมาเป็น module เดี่ยว ๆ ตั้งแต่ EP.7 (Refactoring)

หลักการ: app.py (routes) จะเรียกใช้ฟังก์ชันในไฟล์นี้เท่านั้น
ไม่ยุ่งกับ storage หรือ security ตรง ๆ
"""

from datetime import datetime, timedelta

import security
import storage


MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


class AccountError(Exception):
    """error กลางของระบบบัญชี ใช้ส่งข้อความให้ผู้ใช้เห็น"""
    pass


def register_user(username: str, password: str) -> None:
    """สมัครสมาชิกใหม่"""
    username = (username or "").strip()
    if not username:
        raise AccountError("กรุณากรอกชื่อผู้ใช้")
    if not password:
        raise AccountError("กรุณากรอกรหัสผ่าน")

    users = storage.load_users()
    if username in users:
        raise AccountError("ชื่อผู้ใช้นี้ถูกใช้แล้ว")

    users[username] = {
        "password_hash": security.hash_password(password),
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "failed_attempts": 0,
        "locked_until": "",
    }
    storage.save_users(users)


def _locked_until_datetime(user: dict):
    locked_until = user.get("locked_until")
    if not locked_until:
        return None
    try:
        return datetime.fromisoformat(locked_until)
    except ValueError:
        return None


def authenticate(username: str, password: str) -> bool:
    """ตรวจสอบ login ว่า username/password ถูกต้องหรือไม่"""
    username = (username or "").strip()
    users = storage.load_users()
    user = users.get(username)
    if not user:
        return False

    now = datetime.now()
    locked_until = _locked_until_datetime(user)
    if locked_until and locked_until > now:
        raise AccountError("account locked")

    if security.verify_password(password, user["password_hash"]):
        user["failed_attempts"] = 0
        user["locked_until"] = ""
        storage.save_users(users)
        return True

    failed_attempts = user.get("failed_attempts", 0) + 1
    user["failed_attempts"] = failed_attempts
    if failed_attempts >= MAX_FAILED_ATTEMPTS:
        user["locked_until"] = (now + timedelta(minutes=LOCKOUT_MINUTES)).isoformat(timespec="seconds")
    storage.save_users(users)
    return False


def change_password(username: str, old_password: str, new_password: str) -> None:
    """เปลี่ยนรหัสผ่าน: ต้องยืนยันรหัสเดิมให้ถูกก่อน"""
    username = (username or "").strip()
    users = storage.load_users()
    user = users.get(username)
    if not user:
        raise AccountError("ไม่พบผู้ใช้นี้")

    if not security.verify_password(old_password, user["password_hash"]):
        raise AccountError("รหัสผ่านเดิมไม่ถูกต้อง")

    if not new_password:
        raise AccountError("กรุณากรอกรหัสผ่านใหม่")

    user["password_hash"] = security.hash_password(new_password)
    storage.save_users(users)
