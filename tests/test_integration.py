"""
test_integration.py
Integration test ของเว็บ uncle-auth — ทดสอบผ่าน Flask test client
(เหมือนเปิดเบราว์เซอร์จริง แต่ทำอัตโนมัติ)

สถานะตั้งต้น (หลังจบ EP.7): ต้องเขียวครบ 10 ตัว
รัน:  pytest -v
"""

import importlib
import os
import sys
from datetime import datetime, timedelta

import pytest

# ให้ test มองเห็น module ในโฟลเดอร์โปรเจกต์ (ขึ้นไป 1 ระดับ)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import storage  # noqa: E402
import accounts  # noqa: E402
import app as app_module  # noqa: E402


@pytest.fixture
def client(tmp_path):
    """
    สร้าง test client ใหม่ทุกเทสต์ พร้อมไฟล์ข้อมูลชั่วคราว
    (แต่ละเทสต์เริ่มจากฐานข้อมูลว่าง ไม่ปนกัน)
    """
    test_db = tmp_path / "users.json"
    storage.DB_PATH = str(test_db)

    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


def _register(client, username, password):
    return client.post(
        "/register",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


def _login(client, username, password):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


def _assert_account_locked_message(page_text):
    assert any(
        token in page_text.lower()
        for token in ["locked", "\u0e25\u0e47\u0e2d\u0e01"]
    )


# ---------- register ----------

def test_register_new_user_succeeds(client):
    res = _register(client, "somchai", "pass1234")
    assert res.status_code == 200
    assert "สมัครสมาชิกสำเร็จ" in res.get_data(as_text=True)


def test_register_duplicate_username_fails(client):
    _register(client, "somchai", "pass1234")
    res = _register(client, "somchai", "other999")
    assert "ถูกใช้แล้ว" in res.get_data(as_text=True)


def test_register_empty_username_fails(client):
    res = _register(client, "", "pass1234")
    assert "กรุณากรอกชื่อผู้ใช้" in res.get_data(as_text=True)


def test_password_is_hashed_not_plaintext(client):
    _register(client, "somchai", "pass1234")
    users = storage.load_users()
    assert users["somchai"]["password_hash"] != "pass1234"
    assert len(users["somchai"]["password_hash"]) > 20


# ---------- login ----------

def test_login_with_correct_password_succeeds(client):
    _register(client, "somchai", "pass1234")
    res = _login(client, "somchai", "pass1234")
    assert "สวัสดี somchai" in res.get_data(as_text=True)


def test_login_with_wrong_password_fails(client):
    _register(client, "somchai", "pass1234")
    res = _login(client, "somchai", "wrongpass")
    assert "ไม่ถูกต้อง" in res.get_data(as_text=True)


def test_login_nonexistent_user_fails(client):
    res = _login(client, "ghost", "whatever1")
    assert "ไม่ถูกต้อง" in res.get_data(as_text=True)


def test_login_locks_account_after_five_failed_attempts(client):
    _register(client, "somchai", "pass1234")
    lock_window_start = datetime.now() + timedelta(minutes=14, seconds=50)

    for _ in range(5):
        res = _login(client, "somchai", "wrongpass")
        assert res.status_code == 200

    lock_window_end = datetime.now() + timedelta(minutes=15, seconds=10)
    user = storage.load_users()["somchai"]
    assert user["failed_attempts"] == 5
    assert user["locked_until"]
    locked_until = datetime.fromisoformat(user["locked_until"])
    assert lock_window_start <= locked_until <= lock_window_end

    res = _login(client, "somchai", "pass1234")
    page_text = res.get_data(as_text=True)
    _assert_account_locked_message(page_text)
    assert "somchai" not in page_text


def test_successful_login_after_four_failures_resets_failed_attempts(client):
    _register(client, "somchai", "pass1234")

    for _ in range(4):
        res = _login(client, "somchai", "wrongpass")
        assert res.status_code == 200

    res = _login(client, "somchai", "pass1234")
    assert "somchai" in res.get_data(as_text=True)

    user = storage.load_users()["somchai"]
    assert user["failed_attempts"] == 0
    assert not user.get("locked_until")


# ---------- protected page ----------

def test_dashboard_requires_login(client):
    res = client.get("/dashboard", follow_redirects=True)
    assert "เข้าสู่ระบบ" in res.get_data(as_text=True)
    assert "สวัสดี" not in res.get_data(as_text=True)


# ---------- change password ----------

def test_change_password_with_correct_old_succeeds(client):
    _register(client, "somchai", "pass1234")
    _login(client, "somchai", "pass1234")
    res = client.post(
        "/change-password",
        data={"old_password": "pass1234", "new_password": "newpass99"},
        follow_redirects=True,
    )
    assert "เปลี่ยนรหัสผ่านสำเร็จ" in res.get_data(as_text=True)
    # login ด้วยรหัสใหม่ได้
    client.get("/logout")
    res2 = _login(client, "somchai", "newpass99")
    assert "สวัสดี somchai" in res2.get_data(as_text=True)


def test_change_password_with_wrong_old_fails(client):
    _register(client, "somchai", "pass1234")
    _login(client, "somchai", "pass1234")
    res = client.post(
        "/change-password",
        data={"old_password": "WRONG", "new_password": "newpass99"},
        follow_redirects=True,
    )
    assert "รหัสผ่านเดิมไม่ถูกต้อง" in res.get_data(as_text=True)
