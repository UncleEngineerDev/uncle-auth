# uncle-auth (เว็บ)

User Authentication Module แบบเว็บ (Flask) สำหรับคอร์ส
**OpenClaw and Claude Code 101 - EP.7 (Refactoring)** ของ Uncle Engineer

โปรเจกต์นี้ **ทำงานถูกต้องอยู่แล้ว** เปิดเว็บ สมัคร เข้าสู่ระบบได้จริง
แต่เขียนแบบรก ทุก route กองในไฟล์เดียว HTML ฝังเป็น string ในโค้ด Python
โค้ด hash password ซ้ำ 2 ที่ โหลด users ซ้ำหลายที่

ภารกิจ EP.7 คือใช้ Claude Code **ปรับโครงสร้าง (refactor)** ให้สะอาดขึ้น
โดยพฤติกรรมต้องเหมือนเดิม (เปิดเว็บใช้ได้เหมือนเดิม + test เขียวเท่าเดิม)
แล้วค่อยเพิ่ม feature ใหม่บนโครงสร้างที่สะอาด

## ติดตั้งและรัน

```bash
pip install -r requirements.txt
python app.py
```

เปิดเบราว์เซอร์ไปที่ http://localhost:5000

มี demo user ให้ลองทันที (username: `demo` password: `1234`)

## หน้าที่มี

```
/                หน้าเข้าสู่ระบบ (ฟอร์ม login)
/register        หน้าสมัครสมาชิก
/login           ตรวจรหัสผ่าน (POST)
/dashboard       หน้าหลังเข้าสู่ระบบ (ต้อง login ก่อน)
/logout          ออกจากระบบ
```

## โครงสร้างไฟล์ (ก่อน refactor)

```
uncle-auth/
  app.py             ทุกอย่างกองที่นี่ (route + HTML + hash + อ่านไฟล์)
  test_app.py        integration test ด้วย Flask test client (ตาข่าย)
  users.json         ที่เก็บผู้ใช้ (มี demo user)
  requirements.txt   flask, pytest
  README.md          คู่มือ
```

## รัน test

```bash
pytest test_app.py -v
```

ตอนเริ่มต้องเขียวครบ 8 ตัว นี่คือ "ตาข่าย" ที่จะบอกเราว่า
หลัง refactor แล้วพฤติกรรมยังเหมือนเดิมไหม

## หมายเหตุเรื่องความปลอดภัย

ตัวอย่างนี้ใช้ `hashlib.pbkdf2_hmac` มาตรฐานเพื่อสอนเรื่องโครงสร้างโค้ดเป็นหลัก
ของจริงใน production ควรใช้ไลบรารีเฉพาะทาง (เช่น bcrypt หรือ argon2 ผ่าน passlib)
ใช้ระบบ session ที่ปลอดภัยกว่านี้ และไม่ควรเก็บไฟล์ผู้ใช้ไว้ในโปรเจกต์ตรง ๆ
# uncle-auth
