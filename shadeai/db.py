"""SQLite database schema and persistence helpers for shadeAI."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from werkzeug.security import check_password_hash, generate_password_hash


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "instance" / "shadeai.db"


def get_db_path() -> Path:
    env_path = os.environ.get("SHADEAI_DB_PATH")
    return Path(env_path) if env_path else DEFAULT_DB_PATH


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                preferred_occasions TEXT NOT NULL DEFAULT '["Casual", "Everyday Styling"]',
                privacy_mode TEXT NOT NULL DEFAULT 'discard_photo',
                bio_note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                skin_hex TEXT NOT NULL,
                skin_rgb TEXT NOT NULL,
                undertone TEXT NOT NULL,
                depth_label TEXT NOT NULL,
                ita_angle REAL NOT NULL,
                confidence TEXT NOT NULL,
                lighting_note TEXT NOT NULL,
                face_detected INTEGER NOT NULL DEFAULT 1,
                detector_used TEXT NOT NULL DEFAULT 'MediaPipe',
                regions_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS collections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS saved_colours (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                collection_id INTEGER,
                colour_name TEXT NOT NULL,
                hex_code TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'Core',
                undertone TEXT NOT NULL DEFAULT 'Neutral',
                note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (collection_id) REFERENCES collections(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS saved_outfits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                collection_id INTEGER,
                outfit_id TEXT NOT NULL,
                title TEXT NOT NULL,
                occasion TEXT NOT NULL,
                undertone TEXT NOT NULL,
                pieces_json TEXT NOT NULL,
                tip TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (collection_id) REFERENCES collections(id) ON DELETE SET NULL
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def create_user(name: str, email: str, password: str, db_path: Path | None = None) -> dict[str, Any]:
    conn = get_connection(db_path)
    try:
        now = _utc_now()
        pw_hash = generate_password_hash(password)
        cur = conn.execute(
            """
            INSERT INTO users (name, email, password_hash, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (name.strip(), email.strip().lower(), pw_hash, now),
        )
        user_id = cur.lastrowid
        # Create a default starter collection for every new user
        conn.execute(
            """
            INSERT INTO collections (user_id, name, description, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, "My Favourite Shades", "Saved colours and outfit ideas to revisit anytime.", now),
        )
        conn.commit()
        return get_user_by_id(user_id, db_path)  # type: ignore[return-value]
    finally:
        conn.close()


def authenticate_user(email: str, password: str, db_path: Path | None = None) -> dict[str, Any] | None:
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            return _hydrate_user(row)
        return None
    finally:
        conn.close()


def get_user_by_id(user_id: int, db_path: Path | None = None) -> dict[str, Any] | None:
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return _hydrate_user(row) if row else None
    finally:
        conn.close()


def get_user_by_email(email: str, db_path: Path | None = None) -> dict[str, Any] | None:
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()
        return _hydrate_user(row) if row else None
    finally:
        conn.close()


def update_user_profile(
    user_id: int,
    name: str,
    preferred_occasions: list[str],
    privacy_mode: str,
    bio_note: str,
    db_path: Path | None = None,
) -> dict[str, Any] | None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            UPDATE users
            SET name = ?, preferred_occasions = ?, privacy_mode = ?, bio_note = ?
            WHERE id = ?
            """,
            (
                name.strip(),
                json.dumps(preferred_occasions),
                privacy_mode,
                bio_note.strip(),
                user_id,
            ),
        )
        conn.commit()
        return get_user_by_id(user_id, db_path)
    finally:
        conn.close()


def update_user_password(user_id: int, new_password: str, db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (generate_password_hash(new_password), user_id),
        )
        conn.commit()
    finally:
        conn.close()


def _hydrate_user(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    data.pop("password_hash", None)
    try:
        data["preferred_occasions"] = json.loads(data.get("preferred_occasions") or "[]")
    except json.JSONDecodeError:
        data["preferred_occasions"] = []
    return data


def save_analysis(user_id: int | None, result: dict[str, Any], db_path: Path | None = None) -> dict[str, Any]:
    conn = get_connection(db_path)
    try:
        now = _utc_now()
        cur = conn.execute(
            """
            INSERT INTO analyses (
                user_id, skin_hex, skin_rgb, undertone, depth_label,
                ita_angle, confidence, lighting_note, face_detected,
                detector_used, regions_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                result["skin_hex"],
                json.dumps(result["skin_rgb"]),
                result["undertone"],
                result["depth_label"],
                float(result["ita_angle"]),
                result["confidence"],
                result["lighting_note"],
                1 if result["face_detected"] else 0,
                result["detector_used"],
                json.dumps(result["regions"]),
                now,
            ),
        )
        conn.commit()
        return get_analysis_by_id(cur.lastrowid, db_path)  # type: ignore[return-value]
    finally:
        conn.close()


def get_analysis_by_id(analysis_id: int, db_path: Path | None = None) -> dict[str, Any] | None:
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
        return _hydrate_analysis(row) if row else None
    finally:
        conn.close()


def get_user_analyses(user_id: int, limit: int = 10, db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM analyses WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [_hydrate_analysis(r) for r in rows]
    finally:
        conn.close()


def claim_analysis_for_user(analysis_id: int, user_id: int, db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            "UPDATE analyses SET user_id = ? WHERE id = ? AND user_id IS NULL",
            (user_id, analysis_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_user_analyses(user_id: int, db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM analyses WHERE user_id = ?", (user_id,))
        conn.commit()
    finally:
        conn.close()


def _hydrate_analysis(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    data["skin_rgb"] = json.loads(data["skin_rgb"])
    data["regions"] = json.loads(data["regions_json"])
    data["face_detected"] = bool(data["face_detected"])
    return data


def get_collections(user_id: int, db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM collections WHERE user_id = ? ORDER BY id ASC",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def create_collection(user_id: int, name: str, description: str = "", db_path: Path | None = None) -> dict[str, Any]:
    conn = get_connection(db_path)
    try:
        now = _utc_now()
        cur = conn.execute(
            "INSERT INTO collections (user_id, name, description, created_at) VALUES (?, ?, ?, ?)",
            (user_id, name.strip(), description.strip(), now),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM collections WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)
    finally:
        conn.close()


def delete_collection(user_id: int, collection_id: int, db_path: Path | None = None) -> bool:
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "DELETE FROM collections WHERE id = ? AND user_id = ?",
            (collection_id, user_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def save_colour(
    user_id: int,
    colour_name: str,
    hex_code: str,
    category: str = "Core",
    undertone: str = "Neutral",
    note: str = "",
    collection_id: int | None = None,
    db_path: Path | None = None,
) -> tuple[dict[str, Any], bool]:
    conn = get_connection(db_path)
    try:
        existing = conn.execute(
            "SELECT * FROM saved_colours WHERE user_id = ? AND UPPER(hex_code) = UPPER(?)",
            (user_id, hex_code),
        ).fetchone()
        if existing:
            return dict(existing), False

        if collection_id is None:
            first_col = conn.execute(
                "SELECT id FROM collections WHERE user_id = ? ORDER BY id ASC LIMIT 1",
                (user_id,),
            ).fetchone()
            collection_id = first_col["id"] if first_col else None

        now = _utc_now()
        cur = conn.execute(
            """
            INSERT INTO saved_colours (user_id, collection_id, colour_name, hex_code, category, undertone, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, collection_id, colour_name, hex_code.upper(), category, undertone, note, now),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM saved_colours WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row), True
    finally:
        conn.close()


def remove_saved_colour(user_id: int, saved_colour_id: int, db_path: Path | None = None) -> bool:
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "DELETE FROM saved_colours WHERE id = ? AND user_id = ?",
            (saved_colour_id, user_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_saved_colours(user_id: int, db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT sc.*, c.name AS collection_name
            FROM saved_colours sc
            LEFT JOIN collections c ON sc.collection_id = c.id
            WHERE sc.user_id = ?
            ORDER BY sc.id DESC
            """,
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def save_outfit(
    user_id: int,
    outfit: dict[str, Any],
    collection_id: int | None = None,
    db_path: Path | None = None,
) -> tuple[dict[str, Any], bool]:
    conn = get_connection(db_path)
    try:
        existing = conn.execute(
            "SELECT * FROM saved_outfits WHERE user_id = ? AND outfit_id = ?",
            (user_id, outfit["id"]),
        ).fetchone()
        if existing:
            return _hydrate_outfit(existing), False

        if collection_id is None:
            first_col = conn.execute(
                "SELECT id FROM collections WHERE user_id = ? ORDER BY id ASC LIMIT 1",
                (user_id,),
            ).fetchone()
            collection_id = first_col["id"] if first_col else None

        now = _utc_now()
        cur = conn.execute(
            """
            INSERT INTO saved_outfits (
                user_id, collection_id, outfit_id, title, occasion, undertone, pieces_json, tip, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                collection_id,
                outfit["id"],
                outfit["title"],
                outfit["occasion"],
                outfit["undertone"],
                json.dumps(outfit["pieces"]),
                outfit.get("tip", ""),
                now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM saved_outfits WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _hydrate_outfit(row), True
    finally:
        conn.close()


def remove_saved_outfit(user_id: int, saved_outfit_id: int, db_path: Path | None = None) -> bool:
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "DELETE FROM saved_outfits WHERE id = ? AND user_id = ?",
            (saved_outfit_id, user_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_saved_outfits(user_id: int, db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT so.*, c.name AS collection_name
            FROM saved_outfits so
            LEFT JOIN collections c ON so.collection_id = c.id
            WHERE so.user_id = ?
            ORDER BY so.id DESC
            """,
            (user_id,),
        ).fetchall()
        return [_hydrate_outfit(r) for r in rows]
    finally:
        conn.close()


def _hydrate_outfit(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    data["pieces"] = json.loads(data["pieces_json"])
    return data
