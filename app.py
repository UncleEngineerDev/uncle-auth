"""
uncle-auth (เว็บ) - User Authentication Module ฉบับยังไม่ refactor

โปรแกรมนี้ "ทำงานถูกต้องทุกอย่าง" แต่เขียนแบบรก:
- ทุก route กองอยู่ในไฟล์เดียว
- HTML เขียนเป็น string ฝังในโค้ด Python (ปนกันมั่ว)
- โค้ด hash password ซ้ำกัน 2 ที่ (register และ login)
- โค้ดโหลด/บันทึก users ซ้ำกันหลายที่
- ตรรกะธุรกิจ การอ่านเขียนไฟล์ และการสร้าง HTML ปนกันหมด

ภารกิจ EP.7 คือใช้ Claude Code "ปรับโครงสร้าง" ให้สะอาดขึ้น
โดยพฤติกรรมต้องเหมือนเดิม (เปิดเว็บใช้ได้เหมือนเดิม + test เขียวเท่าเดิม)

หมายเหตุความปลอดภัย: ตัวอย่างนี้ใช้ pbkdf2_hmac มาตรฐานเพื่อสอนเรื่อง
โครงสร้างโค้ด ของจริงควรใช้ bcrypt/argon2 (passlib) และไม่เก็บไฟล์ผู้ใช้
ไว้ในโปรเจกต์ตรง ๆ
"""

import os
import json
import hashlib
from flask import Flask, request, redirect, session

app = Flask(__name__)
app.secret_key = "uncle-engineer-dev-secret"

USERS_FILE = "users.json"


@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")
    return """
    <html><head><meta charset="utf-8"><title>uncle-auth</title>
    <style>
      body { font-family: sans-serif; background:#f4f4f4; display:flex;
             justify-content:center; align-items:center; height:100vh; margin:0; }
      .card { background:#fff; padding:32px; border-radius:12px;
              box-shadow:0 4px 16px rgba(0,0,0,.1); width:300px; }
      h1 { margin-top:0; color:#e8590c; }
      input { width:100%; padding:10px; margin:6px 0; box-sizing:border-box;
              border:1px solid #ccc; border-radius:6px; }
      button { width:100%; padding:10px; background:#e8590c; color:#fff;
               border:none; border-radius:6px; cursor:pointer; font-size:15px; }
      a { color:#e8590c; }
    </style></head>
    <body><div class="card">
      <h1>เข้าสู่ระบบ</h1>
      <form method="post" action="/login">
        <input name="username" placeholder="username" required>
        <input name="password" type="password" placeholder="password" required>
        <button type="submit">เข้าสู่ระบบ</button>
      </form>
      <p>ยังไม่มีบัญชี? <a href="/register">สมัครสมาชิก</a></p>
    </div></body></html>
    """


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return """
        <html><head><meta charset="utf-8"><title>สมัครสมาชิก</title>
        <style>
          body { font-family: sans-serif; background:#f4f4f4; display:flex;
                 justify-content:center; align-items:center; height:100vh; margin:0; }
          .card { background:#fff; padding:32px; border-radius:12px;
                  box-shadow:0 4px 16px rgba(0,0,0,.1); width:300px; }
          h1 { margin-top:0; color:#e8590c; }
          input { width:100%; padding:10px; margin:6px 0; box-sizing:border-box;
                  border:1px solid #ccc; border-radius:6px; }
          button { width:100%; padding:10px; background:#e8590c; color:#fff;
                   border:none; border-radius:6px; cursor:pointer; font-size:15px; }
          a { color:#e8590c; }
        </style></head>
        <body><div class="card">
          <h1>สมัครสมาชิก</h1>
          <form method="post" action="/register">
            <input name="username" placeholder="username" required>
            <input name="password" type="password" placeholder="password" required>
            <button type="submit">สมัคร</button>
          </form>
          <p><a href="/">กลับไปหน้าเข้าสู่ระบบ</a></p>
        </div></body></html>
        """
    username = request.form["username"]
    password = request.form["password"]
    # โหลด users (ก้อนนี้ซ้ำกับใน login)
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            users = json.load(f)
    else:
        users = {}
    if username in users:
        return "ผู้ใช้นี้มีอยู่แล้ว <a href='/register'>ลองใหม่</a>"
    # hash password (ก้อนนี้ซ้ำกับใน login)
    salt = os.urandom(16).hex()
    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100000
    ).hex()
    users[username] = {"salt": salt, "hash": hashed}
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)
    session["user"] = username
    return redirect("/dashboard")


@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    # โหลด users (ซ้ำกับใน register)
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            users = json.load(f)
    else:
        users = {}
    if username not in users:
        return "ไม่พบผู้ใช้ <a href='/'>ลองใหม่</a>"
    # hash password (ซ้ำกับใน register)
    salt = users[username]["salt"]
    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100000
    ).hex()
    if hashed == users[username]["hash"]:
        session["user"] = username
        return redirect("/dashboard")
    return "รหัสผ่านไม่ถูกต้อง <a href='/'>ลองใหม่</a>"


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    user = session["user"]
    return (
        """
    <html><head><meta charset="utf-8"><title>dashboard</title>
    <style>
      body { font-family: sans-serif; background:#f4f4f4; display:flex;
             justify-content:center; align-items:center; height:100vh; margin:0; }
      .card { background:#fff; padding:32px; border-radius:12px;
              box-shadow:0 4px 16px rgba(0,0,0,.1); width:300px; text-align:center; }
      h1 { color:#e8590c; }
      a { display:inline-block; margin-top:12px; color:#fff; background:#e8590c;
          padding:10px 20px; border-radius:6px; text-decoration:none; }
    </style></head>
    <body><div class="card">
      <h1>สวัสดี """
        + user
        + """</h1>
      <p>คุณเข้าสู่ระบบเรียบร้อยแล้ว</p>
      <a href="/logout">ออกจากระบบ</a>
    </div></body></html>
    """
    )


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
