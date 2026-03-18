import sqlite3
import os
from datetime import datetime

# --- DATABASE PATH (SAFE & PORTABLE) ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_FILE = os.path.join(BASE_DIR, "data", "bot_database.db")


# --- DB INIT ---
def get_connection():
    return sqlite3.connect(DATABASE_FILE)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_balances (
        user_id TEXT PRIMARY KEY,
        balance INTEGER NOT NULL DEFAULT 0,
        bank_balance INTEGER NOT NULL DEFAULT 0,
        last_earning_time TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS last_earning_time (
        user_id TEXT PRIMARY KEY,
        last_earning TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_ownership (
        user_id TEXT PRIMARY KEY,
        autoshop INTEGER NOT NULL DEFAULT 0,
        apartment INTEGER NOT NULL DEFAULT 0,
        diploma INTEGER NOT NULL DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()


# --- BALANCE ---
def get_user_balance(user_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT balance, bank_balance FROM user_balances WHERE user_id = ?",
        (user_id,)
    )
    result = cursor.fetchone()
    conn.close()
    return result if result else (0, 0)


def update_user_balance(user_id: str, balance: int, bank_balance: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO user_balances (user_id, balance, bank_balance)
    VALUES (?, ?, ?)
    ON CONFLICT(user_id)
    DO UPDATE SET balance = excluded.balance,
                  bank_balance = excluded.bank_balance
    """, (user_id, balance, bank_balance))
    conn.commit()
    conn.close()


# --- BANK ---
def get_bank_balance(user_id: str):
    _, bank_balance = get_user_balance(user_id)
    return bank_balance


def update_bank_balance(user_id: str, bank_balance: int):
    balance, _ = get_user_balance(user_id)
    update_user_balance(user_id, balance, bank_balance)


# --- DAILY ---
def get_last_earning_time(user_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT last_earning FROM last_earning_time WHERE user_id = ?",
        (user_id,)
    )
    result = cursor.fetchone()
    conn.close()
    return datetime.fromisoformat(result[0]) if result else None


def update_last_earning_time(user_id: str, last_earning: datetime):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO last_earning_time (user_id, last_earning)
    VALUES (?, ?)
    ON CONFLICT(user_id)
    DO UPDATE SET last_earning = excluded.last_earning
    """, (user_id, last_earning.isoformat()))
    conn.commit()
    conn.close()


# --- OWNERSHIP ---
def get_user_ownership(user_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT autoshop, apartment, diploma
    FROM user_ownership
    WHERE user_id = ?
    """, (user_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return {"autoshop": 0, "apartment": 0, "diploma": 0}

    return {
        "autoshop": row[0],
        "apartment": row[1],
        "diploma": row[2]
    }


def set_user_ownership(user_id: str, field: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"""
    INSERT INTO user_ownership (user_id, {field})
    VALUES (?, 1)
    ON CONFLICT(user_id)
    DO UPDATE SET {field} = 1
    """, (user_id,))
    conn.commit()
    conn.close()


def has_diploma(user_id: str) -> bool:
    ownership = get_user_ownership(user_id)
    return ownership["diploma"] == 1
