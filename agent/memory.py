import sqlite3
import os
from datetime import datetime
from typing import Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent_memory.db")


def init_db():
    """Inisialisasi database dan buat tabel jika belum ada."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_name TEXT UNIQUE NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS chat_histories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('user', 'ai', 'system')),
            message TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        );

        CREATE TABLE IF NOT EXISTS tool_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            tool_name TEXT NOT NULL,
            input_data TEXT,
            output_data TEXT,
            status TEXT DEFAULT 'success' CHECK(status IN ('success', 'error')),
            executed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES chat_histories(id)
        );
    """)

    conn.commit()
    conn.close()


def get_or_create_session(session_name: str) -> int:
    """Ambil session yang ada atau buat baru. Return session ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM sessions WHERE session_name = ?", (session_name,))
    row = cursor.fetchone()

    if row:
        session_id = row[0]
    else:
        cursor.execute("INSERT INTO sessions (session_name) VALUES (?)", (session_name,))
        conn.commit()
        session_id = cursor.lastrowid

    conn.close()
    return session_id


def list_sessions() -> list[dict]:
    """Ambil daftar semua sesi yang tersimpan."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, session_name, created_at FROM sessions ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "created_at": r[2]} for r in rows]


def save_message(session_id: int, role: str, message: str) -> int:
    """Simpan pesan ke chat_histories. Return chat ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_histories (session_id, role, message) VALUES (?, ?, ?)",
        (session_id, role, message)
    )
    conn.commit()
    chat_id = cursor.lastrowid
    conn.close()
    return chat_id


def save_tool_log(chat_id: Optional[int], tool_name: str, input_data: str, output_data: str, status: str = "success"):
    """Catat eksekusi tool ke tool_logs."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tool_logs (chat_id, tool_name, input_data, output_data, status) VALUES (?, ?, ?, ?, ?)",
        (chat_id, tool_name, input_data, output_data, status)
    )
    conn.commit()
    conn.close()


def load_chat_history(session_id: int, limit: int = 20) -> list[dict]:
    """Ambil riwayat chat dari sesi tertentu untuk context window LLM."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """SELECT role, message FROM chat_histories
           WHERE session_id = ?
           ORDER BY timestamp DESC
           LIMIT ?""",
        (session_id, limit)
    )
    rows = cursor.fetchall()
    conn.close()
    # Kembalikan urutan kronologis (oldest first)
    return [{"role": r[0], "message": r[1]} for r in reversed(rows)]
