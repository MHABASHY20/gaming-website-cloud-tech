from database import get_connection


def get_all_games() -> list:
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM games ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_game_by_id(game_id: int) -> dict | None:
    conn = get_connection()
    try:
        game = conn.execute("SELECT * FROM games WHERE id = ?", (game_id,)).fetchone()
        if not game:
            return None
        game_dict = dict(game)

        reviews = conn.execute("""
            SELECT r.id, r.rating, r.body, r.created_at, u.username
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            WHERE r.game_id = ?
            ORDER BY r.created_at DESC
        """, (game_id,)).fetchall()

        game_dict["reviews"] = [dict(r) for r in reviews]
        return game_dict
    finally:
        conn.close()


def create_game(title: str, genre: str, platform: str, release_year: int) -> dict:
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO games (title, genre, platform, release_year) VALUES (?, ?, ?, ?)",
            (title, genre, platform, release_year),
        )
        conn.commit()
        return get_game_by_id(cursor.lastrowid)
    finally:
        conn.close()


def update_game(game_id: int, title: str, genre: str, platform: str, release_year: int) -> dict | None:
    conn = get_connection()
    try:
        game = conn.execute("SELECT id FROM games WHERE id = ?", (game_id,)).fetchone()
        if not game:
            return None
        conn.execute(
            "UPDATE games SET title=?, genre=?, platform=?, release_year=? WHERE id=?",
            (title, genre, platform, release_year, game_id),
        )
        conn.commit()
        return get_game_by_id(game_id)
    finally:
        conn.close()


def delete_game(game_id: int) -> bool:
    conn = get_connection()
    try:
        game = conn.execute("SELECT id FROM games WHERE id = ?", (game_id,)).fetchone()
        if not game:
            return False
        conn.execute("DELETE FROM games WHERE id = ?", (game_id,))
        conn.commit()
        return True
    finally:
        conn.close()
