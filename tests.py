import pytest
import os
import sqlite3

os.environ["DB_PATH"] = "test_gamelibrary.db"
os.environ["JWT_SECRET"] = "test_secret"

from database import init_db, get_connection
from services import auth_service, games_service, reviews_service


@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    yield
    conn = get_connection()
    conn.execute("DELETE FROM reviews")
    conn.execute("DELETE FROM games")
    conn.execute("DELETE FROM users")
    conn.commit()
    conn.close()


def test_register_user_success():
    result = auth_service.register_user("testuser", "test@example.com", "password123")
    assert "id" in result
    assert result["username"] == "testuser"


def test_register_duplicate_user():
    auth_service.register_user("testuser", "test@example.com", "password123")
    result = auth_service.register_user("testuser", "test@example.com", "password123")
    assert "error" in result


def test_login_success():
    auth_service.register_user("loginuser", "login@example.com", "password123")
    result = auth_service.login_user("login@example.com", "password123")
    assert "access_token" in result


def test_login_wrong_password():
    auth_service.register_user("loginuser2", "login2@example.com", "password123")
    result = auth_service.login_user("login2@example.com", "wrongpassword")
    assert "error" in result


def test_create_game():
    game = games_service.create_game("Elden Ring", "RPG", "PC", 2022)
    assert game["title"] == "Elden Ring"
    assert game["genre"] == "RPG"


def test_get_game_not_found():
    game = games_service.get_game_by_id(9999)
    assert game is None


def test_delete_game():
    game = games_service.create_game("Celeste", "Platformer", "Switch", 2018)
    deleted = games_service.delete_game(game["id"])
    assert deleted is True
    assert games_service.get_game_by_id(game["id"]) is None


def test_create_review():
    user = auth_service.register_user("reviewer", "rev@example.com", "password123")
    game = games_service.create_game("Hades", "Roguelike", "PC", 2020)
    review = reviews_service.create_review(user["id"], game["id"], 9, "Absolutely amazing!")
    assert review["rating"] == 9
    assert review["username"] == "reviewer"


def test_review_forbidden_delete():
    user1 = auth_service.register_user("user1", "u1@example.com", "password123")
    user2 = auth_service.register_user("user2", "u2@example.com", "password123")
    game = games_service.create_game("Hollow Knight", "Metroidvania", "PC", 2017)
    review = reviews_service.create_review(user1["id"], game["id"], 10, "Masterpiece")
    result = reviews_service.delete_review(review["id"], user2["id"])
    assert result == "forbidden"


def test_review_invalid_game():
    user = auth_service.register_user("user3", "u3@example.com", "password123")
    result = reviews_service.create_review(user["id"], 9999, 5, "This game doesn't exist")
    assert result is None
