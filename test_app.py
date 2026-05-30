"""
test_app.py - ตาข่ายความปลอดภัย (safety net) สำหรับการ refactor เว็บ

เป็น integration test ที่ใช้ Flask test client ยิง request ไปที่ route จริง
แล้วตรวจ "พฤติกรรม" (status code, ข้อความใน response, การ redirect)
ไม่ได้ตรวจโครงสร้างภายในว่าโค้ดอยู่ไฟล์ไหน

=> ไม่ว่าจะ refactor app.py แตกเป็นกี่ไฟล์ ถ้าพฤติกรรมเหมือนเดิม test ชุดนี้ยังเขียว
นี่คือหลักการ "test เขียวก่อน-หลัง" ของการ refactor

แต่ละ test ใช้ users.json ในโฟลเดอร์ชั่วคราว (ผ่าน monkeypatch + chdir)
จึงไม่เลอะ users.json จริงของโปรเจกต์
"""

import importlib
import pytest


@pytest.fixture
def client(tmp_path, monkeypatch):
    # ให้แอปทำงานในโฟลเดอร์ชั่วคราว users.json จะถูกสร้างที่นั่น
    monkeypatch.chdir(tmp_path)
    import app as app_module
    importlib.reload(app_module)
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


def register(client, username, password):
    return client.post(
        "/register",
        data={"username": username, "password": password},
        follow_redirects=False,
    )


def login(client, username, password):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=False,
    )


def test_home_shows_login_form(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "เข้าสู่ระบบ" in res.get_data(as_text=True)


def test_register_creates_user_and_logs_in(client):
    res = register(client, "uncle", "1234")
    # สมัครเสร็จควร redirect ไป dashboard
    assert res.status_code == 302
    assert "/dashboard" in res.headers["Location"]


def test_register_duplicate_is_rejected(client):
    register(client, "uncle", "1234")
    res = register(client, "uncle", "5678")
    assert "มีอยู่แล้ว" in res.get_data(as_text=True)


def test_login_with_correct_password_redirects(client):
    register(client, "uncle", "1234")
    client.get("/logout")
    res = login(client, "uncle", "1234")
    assert res.status_code == 302
    assert "/dashboard" in res.headers["Location"]


def test_login_with_wrong_password(client):
    register(client, "uncle", "1234")
    client.get("/logout")
    res = login(client, "uncle", "9999")
    assert "รหัสผ่านไม่ถูกต้อง" in res.get_data(as_text=True)


def test_dashboard_requires_login(client):
    # ยังไม่ login เข้าหน้า dashboard ต้องถูกเด้งกลับ
    res = client.get("/dashboard", follow_redirects=False)
    assert res.status_code == 302
    assert res.headers["Location"].endswith("/")


def test_dashboard_shows_username_after_login(client):
    register(client, "uncle", "1234")
    res = client.get("/dashboard")
    assert res.status_code == 200
    assert "uncle" in res.get_data(as_text=True)


def test_logout_clears_session(client):
    register(client, "uncle", "1234")
    client.get("/logout")
    res = client.get("/dashboard", follow_redirects=False)
    assert res.status_code == 302
