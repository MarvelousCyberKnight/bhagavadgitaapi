"""
db.py — small helper module that handles all SQLite access.

Keeping this separate from app.py means the Flask routes never write raw
SQL themselves; they just call these functions. Makes it easy to test and
easy to swap the DB file later.
"""

import sqlite3

DB_PATH = "slokas.db"


def get_connection():
    """Open a new connection with row access by column name (like a dict)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row):
    return dict(row) if row else None


def rows_to_list(rows):
    return [dict(r) for r in rows]


# ---------- Chapters ----------

def get_all_chapters():
    conn = get_connection()
    rows = conn.execute(
        "SELECT chapter_id, chapter_name FROM chapters ORDER BY chapter_id"
    ).fetchall()
    conn.close()
    return rows_to_list(rows)


def get_chapter_by_id(chapter_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT chapter_id, chapter_name FROM chapters WHERE chapter_id = ?",
        (chapter_id,),
    ).fetchone()
    conn.close()
    return row_to_dict(row)


# ---------- Slokas ----------

def get_all_slokas(limit=None, offset=0):
    conn = get_connection()
    query = "SELECT * FROM slokas ORDER BY chapter_id, CAST(sloka_num AS INTEGER)"
    params = ()
    if limit is not None:
        query += " LIMIT ? OFFSET ?"
        params = (limit, offset)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows_to_list(rows)


def get_sloka_by_id(sloka_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM slokas WHERE sloka_id = ?", (sloka_id,)
    ).fetchone()
    conn.close()
    return row_to_dict(row)


def get_slokas_by_chapter(chapter_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM slokas WHERE chapter_id = ? ORDER BY CAST(sloka_num AS INTEGER)",
        (chapter_id,),
    ).fetchall()
    conn.close()
    return rows_to_list(rows)


def get_sloka_by_chapter_and_num(chapter_id, sloka_num):
    """
    Some verses are recorded as a combined block, e.g. sloka_num = "16-18"
    meaning verses 16, 17 and 18 share one entry. So if someone asks for
    verse 17 in that chapter, this should still return that "16-18" row.

    Strategy:
    1. Try an exact string match first (covers plain numbers, and also
       covers someone directly requesting "16-18").
    2. If that fails and the requested value is a plain number, scan the
       chapter's ranged entries ("start-end") and return the one whose
       range contains that number.
    """
    conn = get_connection()

    row = conn.execute(
        "SELECT * FROM slokas WHERE chapter_id = ? AND sloka_num = ?",
        (chapter_id, str(sloka_num)),
    ).fetchone()
    if row:
        conn.close()
        return row_to_dict(row)

    try:
        target = int(sloka_num)
    except (TypeError, ValueError):
        conn.close()
        return None

    ranged_rows = conn.execute(
        "SELECT * FROM slokas WHERE chapter_id = ? AND sloka_num LIKE '%-%'",
        (chapter_id,),
    ).fetchall()
    conn.close()

    for r in ranged_rows:
        parts = r["sloka_num"].split("-")
        if len(parts) != 2:
            continue
        try:
            start, end = int(parts[0]), int(parts[1])
        except ValueError:
            continue
        if start <= target <= end:
            return row_to_dict(r)

    return None


def get_random_sloka():
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM slokas ORDER BY RANDOM() LIMIT 1"
    ).fetchone()
    conn.close()
    return row_to_dict(row)


def get_random_sloka_by_speakers(speakers):
    """Random sloka, restricted to a given list of speakers."""
    conn = get_connection()
    placeholders = ",".join("?" for _ in speakers)
    row = conn.execute(
        f"SELECT * FROM slokas WHERE speaker IN ({placeholders}) ORDER BY RANDOM() LIMIT 1",
        tuple(speakers),
    ).fetchone()
    conn.close()
    return row_to_dict(row)



    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT speaker FROM slokas WHERE speaker IS NOT NULL ORDER BY speaker"
    ).fetchall()
    conn.close()
    return [r["speaker"] for r in rows]


def get_slokas_by_speaker(speaker):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM slokas WHERE speaker = ? ORDER BY chapter_id, CAST(sloka_num AS INTEGER)",
        (speaker,),
    ).fetchall()
    conn.close()
    return rows_to_list(rows)
