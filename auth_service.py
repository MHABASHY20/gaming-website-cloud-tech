import os
import jwt

import bcrypt
from datetime import datetime, timedelta, timezone
from database import get_connection

SECRET_KEY = os.getenv("JWT_SECRET", "changeme_in_production")
ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_token(user_id: int, username: str) -> str:
    payload = {
        "user_id": user_id,
        "username": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def register_user(username: str, email: str, password: str) -> dict:
    conn = get_connection()
    try:
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ? OR username = ?", (email, username)
        ).fetchone()
        if existing:
            return {"error": "Username or email already taken"}

        hashed = hash_password(password)
        cursor = conn.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, hashed),
        )
        conn.commit()
        return {"id": cursor.lastrowid, "username": username, "email": email}
    finally:
        conn.close()


def login_user(email: str, password: str) -> dict:
    conn = get_connection()
    try:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user or not verify_password(password, user["password"]):
            return {"error": "Invalid email or password"}

        token = create_token(user["id"], user["username"])
        return {"access_token": token, "token_type": "bearer"}
    finally:
        conn.close()
