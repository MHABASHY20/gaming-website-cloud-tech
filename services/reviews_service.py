from database import get_connection


def get_all_reviews() -> list:
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT r.id, r.rating, r.body, r.created_at,
                   u.username, g.title as game_title, r.game_id, r.user_id
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            JOIN games g ON r.game_id = g.id
            ORDER BY r.created_at DESC
        """).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def create_review(user_id: int, game_id: int, rating: int, body: str) -> dict | None:
    conn = get_connection()
    try:
        game = conn.execute("SELECT id FROM games WHERE id = ?", (game_id,)).fetchone()
        if not game:
            return None

        cursor = conn.execute(
            "INSERT INTO reviews (user_id, game_id, rating, body) VALUES (?, ?, ?, ?)",
            (user_id, game_id, rating, body),
        )
        conn.commit()

        review = conn.execute("""
            SELECT r.id, r.rating, r.body, r.created_at, r.user_id, r.game_id,
                   u.username, g.title as game_title
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            JOIN games g ON r.game_id = g.id
            WHERE r.id = ?
        """, (cursor.lastrowid,)).fetchone()
        return dict(review)
    finally:
        conn.close()


def update_review(review_id: int, user_id: int, rating: int, body: str) -> dict | str | None:
    conn = get_connection()
    try:
        review = conn.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
        if not review:
            return None
        if review["user_id"] != user_id:
            return "forbidden"

        conn.execute(
            "UPDATE reviews SET rating=?, body=? WHERE id=?",
            (rating, body, review_id),
        )
        conn.commit()

        updated = conn.execute("""
            SELECT r.id, r.rating, r.body, r.created_at, r.user_id, r.game_id,
                   u.username, g.title as game_title
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            JOIN games g ON r.game_id = g.id
            WHERE r.id = ?
        """, (review_id,)).fetchone()
        return dict(updated)
    finally:
        conn.close()


def delete_review(review_id: int, user_id: int) -> str | bool:
    conn = get_connection()
    try:
        review = conn.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
        if not review:
            return "not_found"
        if review["user_id"] != user_id:
            return "forbidden"

        conn.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
        conn.commit()
        return True
    finally:
        conn.close()
