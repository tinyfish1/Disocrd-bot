import sqlite3
import json
from datetime import datetime

DATABASE_FILE = "data/bot_database.db"


# =====================
# DATABASE CONNECTION
# =====================

def get_connection():
    return sqlite3.connect(DATABASE_FILE)


# =====================
# CREATE TABLES
# =====================

def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_balances (
        user_id TEXT PRIMARY KEY,
        balance INTEGER DEFAULT 0,
        bank_balance INTEGER DEFAULT 0,
        job TEXT DEFAULT 'Unemployed',
        job_level INTEGER DEFAULT 1,
        shifts INTEGER DEFAULT 0,
        word_count INTEGER DEFAULT 0,
        last_earning_time TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_ownership (
        user_id TEXT PRIMARY KEY,
        autoshop BOOLEAN DEFAULT 0,
        apartment BOOLEAN DEFAULT 0,
        diploma BOOLEAN DEFAULT 0,
        cars TEXT DEFAULT '[]',
        boats TEXT DEFAULT '[]',
        planes TEXT DEFAULT '[]'
    )
    """)

    conn.commit()
    conn.close()


create_tables()


# =====================
# USER CREATION
# =====================

def ensure_user_exists(user_id: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO user_balances (user_id)
    VALUES (?)
    ON CONFLICT(user_id) DO NOTHING
    """, (user_id,))

    cursor.execute("""
    INSERT INTO user_ownership (user_id)
    VALUES (?)
    ON CONFLICT(user_id) DO NOTHING
    """, (user_id,))

    conn.commit()
    conn.close()


# =====================
# USER BALANCES
# =====================

def get_user_balance(user_id: str):

    ensure_user_exists(user_id)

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

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE user_balances
    SET balance = ?, bank_balance = ?
    WHERE user_id = ?
    """, (balance, bank_balance, user_id))

    conn.commit()
    conn.close()


# =====================
# BANK
# =====================

def get_bank_balance(user_id: str):

    balance, bank = get_user_balance(user_id)
    return bank


def update_bank_balance(user_id: str, new_bank_balance: int):

    balance, bank = get_user_balance(user_id)
    update_user_balance(user_id, balance, new_bank_balance)


# =====================
# JOB SYSTEM
# =====================

def get_user_job(user_id: str):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT job FROM user_balances WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()
    conn.close()

    if result and result[0]:
        return result[0]

    return "Unemployed"


def update_user_job(user_id: str, job: str):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE user_balances SET job = ? WHERE user_id = ?",
        (job, user_id)
    )

    conn.commit()
    conn.close()


# =====================
# JOB LEVEL
# =====================

def get_job_level(user_id: str):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT job_level FROM user_balances WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 1


def update_job_level(user_id: str, level: int):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE user_balances SET job_level = ? WHERE user_id = ?",
        (level, user_id)
    )

    conn.commit()
    conn.close()


# =====================
# SHIFT SYSTEM
# =====================

def get_user_shifts(user_id: str):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT shifts FROM user_balances WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 0


def update_user_shifts(user_id: str, shifts: int):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE user_balances SET shifts = ? WHERE user_id = ?",
        (shifts, user_id)
    )

    conn.commit()
    conn.close()


# =====================
# WORD COUNT
# =====================

def get_word_count(user_id: str):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT word_count FROM user_balances WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 0


def update_word_count(user_id: str, count: int):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE user_balances SET word_count = ? WHERE user_id = ?",
        (count, user_id)
    )

    conn.commit()
    conn.close()


# =====================
# COOLDOWN TIME
# =====================

def get_last_earning_time(user_id: str):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT last_earning_time FROM user_balances WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()
    conn.close()

    if result and result[0]:
        return datetime.fromisoformat(result[0])

    return None


def update_last_earning_time(user_id: str, time: datetime):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE user_balances SET last_earning_time = ? WHERE user_id = ?",
        (time.isoformat(), user_id)
    )

    conn.commit()
    conn.close()


# =====================
# OWNERSHIP
# =====================

def get_user_ownership(user_id: str):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT autoshop, apartment, diploma, cars, boats, planes FROM user_ownership WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()
    conn.close()

    if not result:
        return {
            "autoshop": False,
            "apartment": False,
            "diploma": False,
            "cars": [],
            "boats": [],
            "planes": []
        }

    return {
        "autoshop": result[0],
        "apartment": result[1],
        "diploma": result[2],
        "cars": json.loads(result[3]),
        "boats": json.loads(result[4]),
        "planes": json.loads(result[5])
    }


def update_user_ownership(user_id: str, ownership: dict):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE user_ownership
    SET autoshop = ?,
        apartment = ?,
        diploma = ?,
        cars = ?,
        boats = ?,
        planes = ?
    WHERE user_id = ?
    """, (
        ownership.get("autoshop", False),
        ownership.get("apartment", False),
        ownership.get("diploma", False),
        json.dumps(ownership.get("cars", [])),
        json.dumps(ownership.get("boats", [])),
        json.dumps(ownership.get("planes", [])),
        user_id
    ))

    conn.commit()
    conn.close()


# =====================
# LEADERBOARD
# =====================

def get_top_users(limit=10):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_id, balance, bank_balance
        FROM user_balances
        ORDER BY (balance + bank_balance) DESC
        LIMIT ?
    """, (limit,))

    result = cursor.fetchall()
    conn.close()

    return result


# =====================
# RESET ECONOMY
# =====================

def reset_all_economy():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE user_balances
        SET balance = 0,
            bank_balance = 0,
            job = 'Unemployed',
            job_level = 1,
            shifts = 0,
            word_count = 0
    """)

    cursor.execute("""
        UPDATE user_ownership
        SET autoshop = 0,
            apartment = 0,
            diploma = 0,
            cars = '[]',
            boats = '[]',
            planes = '[]'
    """)
    # ================Companies
    cursor.execute("""
        UPDATE user_companies
        SET company_name = NULL,
            display_tag = 0 
    """)
    # ================Labs
    cursor.execute("""
        UPDATE user_labs
        SET
        meth_lab = 0,
        coke_lab = 0,
        weed_lab = 0,
        heroin_lab = 0,
        meth_cooks = 0,
        coke_cooks = 0,
        weed_cooks = 0,
        heroin_cooks = 0,
        meth_stock = 0,
        coke_stock = 0,
        weed_stock = 0,
        heroin_stock = 0,
        meth_running = 0,
        coke_running = 0,
        weed_running = 0,
        heroin_running = 0,
        meth_storage = 1,
        coke_storage = 1,
        weed_storage = 1,
        heroin_storage = 1
    """)

    conn.commit()
    conn.close()


def reset_user(user_id: str):

    ensure_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE user_balances
        SET balance = 0,
            bank_balance = 0,
            job = 'Unemployed',
            job_level = 1,
            shifts = 0,
            word_count = 0
        WHERE user_id = ?
    """, (user_id,))
    # ================Ownership
    cursor.execute("""
        UPDATE user_ownership
        SET autoshop = 0,
            apartment = 0,
            diploma = 0,
            cars = '[]',
            boats = '[]',
            planes = '[]'
        WHERE user_id = ?
    """, (user_id,))
    # ================Company
    cursor.execute("""
        UPDATE user_companies
        SET company_name = NULL,
            display_tag = 0 
        WHERE user_id = ?
    """, (user_id,))
    # ================Labs
    cursor.execute("""
        UPDATE user_labs
        SET
        meth_lab = 0,
        coke_lab = 0,
        weed_lab = 0,
        heroin_lab = 0,
        meth_cooks = 0,
        coke_cooks = 0,
        weed_cooks = 0,
        heroin_cooks = 0,
        meth_stock = 0,
        coke_stock = 0,
        weed_stock = 0,
        heroin_stock = 0,
        meth_running = 0,
        coke_running = 0,
        weed_running = 0,
        heroin_running = 0,
        meth_storage = 1,
        coke_storage = 1,
        weed_storage = 1,
        heroin_storage = 1
        WHERE user_id = ?
    """, (user_id,))


    conn.commit()
    conn.close()
# =====================
# ADD OWNERSHIP
# =====================

def add_to_ownership(user_id: str, category: str, item_id: str):

    ensure_user_exists(user_id)

    ownership = get_user_ownership(user_id)

    # VEHICLES
    if category == "car":
        ownership["cars"].append(item_id)

    elif category == "boat":
        ownership["boats"].append(item_id)

    elif category == "air":
        ownership["planes"].append(item_id)

    # ITEMS
    elif category == "item":
        if item_id in ["autoshop", "apartment", "diploma"]:
            ownership[item_id] = True

    update_user_ownership(user_id, ownership)
# =====================
# COMPANY SYSTEM TABLE
# =====================

def create_company_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_companies (
        user_id TEXT PRIMARY KEY,
        company_name TEXT,
        display_tag INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()


create_company_tables()


# =====================
# ENSURE COMPANY EXISTS
# =====================

def ensure_company_exists(user_id: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO user_companies (user_id)
    VALUES (?)
    ON CONFLICT(user_id) DO NOTHING
    """, (user_id,))

    conn.commit()
    conn.close()


# =====================
# GET USER COMPANY
# =====================

def get_user_company(user_id: str):

    ensure_company_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT company_name, display_tag FROM user_companies WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()

    conn.close()

    if not result:
        return {"name": None, "display": 0}

    return {
        "name": result[0],
        "display": result[1]
    }


# =====================
# UPDATE COMPANY
# =====================

def update_user_company(user_id: str, company_name: str, display: int):

    ensure_company_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE user_companies
    SET company_name = ?, display_tag = ?
    WHERE user_id = ?
    """, (company_name, display, user_id))

    conn.commit()
    conn.close()


# =====================
# CHECK IF USER HAS COMPANY
# =====================

def user_has_company(user_id: str):

    data = get_user_company(user_id)

    if not data:
        return False

    return bool(data["name"])


# =====================
# LAB SYSTEM TABLE
# =====================

def create_lab_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_labs (
        user_id TEXT PRIMARY KEY,

        meth_lab INTEGER DEFAULT 0,
        coke_lab INTEGER DEFAULT 0,
        weed_lab INTEGER DEFAULT 0,
        heroin_lab INTEGER DEFAULT 0,

        meth_cooks INTEGER DEFAULT 0,
        coke_cooks INTEGER DEFAULT 0,
        weed_cooks INTEGER DEFAULT 0,
        heroin_cooks INTEGER DEFAULT 0,

        meth_stock INTEGER DEFAULT 0,
        coke_stock INTEGER DEFAULT 0,
        weed_stock INTEGER DEFAULT 0,
        heroin_stock INTEGER DEFAULT 0,

        meth_running INTEGER DEFAULT 0,
        coke_running INTEGER DEFAULT 0,
        weed_running INTEGER DEFAULT 0,
        heroin_running INTEGER DEFAULT 0,

        meth_storage INTEGER DEFAULT 1,
        coke_storage INTEGER DEFAULT 1,
        weed_storage INTEGER DEFAULT 1,
        heroin_storage INTEGER DEFAULT 1
    )
    """)

    conn.commit()
    conn.close()


create_lab_tables()


# =====================
# ENSURE LAB USER EXISTS
# =====================

def ensure_lab_user_exists(user_id: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO user_labs (user_id)
    VALUES (?)
    ON CONFLICT(user_id) DO NOTHING
    """, (user_id,))

    conn.commit()
    conn.close()


# =====================
# GET USER LAB DATA
# =====================

def get_user_labs(user_id: str):

    ensure_lab_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM user_labs WHERE user_id = ?",
        (user_id,)
    )

    row = cursor.fetchone()

    conn.close()

    if not row:
        return None

    keys = [
        "user_id",
        "meth_lab","coke_lab","weed_lab","heroin_lab",
        "meth_cooks","coke_cooks","weed_cooks","heroin_cooks",
        "meth_stock","coke_stock","weed_stock","heroin_stock",
        "meth_running","coke_running","weed_running","heroin_running",
        "meth_storage","coke_storage","weed_storage","heroin_storage"
    ]

    return dict(zip(keys,row))


# =====================
# UPDATE USER LAB DATA
# =====================

def update_user_labs(user_id: str, labs: dict):

    ensure_lab_user_exists(user_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE user_labs
    SET
        meth_lab = ?,
        coke_lab = ?,
        weed_lab = ?,
        heroin_lab = ?,

        meth_cooks = ?,
        coke_cooks = ?,
        weed_cooks = ?,
        heroin_cooks = ?,

        meth_stock = ?,
        coke_stock = ?,
        weed_stock = ?,
        heroin_stock = ?,

        meth_running = ?,
        coke_running = ?,
        weed_running = ?,
        heroin_running = ?,

        meth_storage = ?,
        coke_storage = ?,
        weed_storage = ?,
        heroin_storage = ?

    WHERE user_id = ?
    """, (

        labs["meth_lab"],
        labs["coke_lab"],
        labs["weed_lab"],
        labs["heroin_lab"],

        labs["meth_cooks"],
        labs["coke_cooks"],
        labs["weed_cooks"],
        labs["heroin_cooks"],

        labs["meth_stock"],
        labs["coke_stock"],
        labs["weed_stock"],
        labs["heroin_stock"],

        labs["meth_running"],
        labs["coke_running"],
        labs["weed_running"],
        labs["heroin_running"],

        labs["meth_storage"],
        labs["coke_storage"],
        labs["weed_storage"],
        labs["heroin_storage"],

        user_id
    ))

    conn.commit()
    conn.close()


# =====================
# LAB STORAGE CAPACITY
# =====================

def get_lab_capacity(user_id: str, lab: str):

    labs = get_user_labs(user_id)

    storage = labs[f"{lab}_storage"]

    return storage * 20
# =====================
# GET ALL USERS
# =====================

def get_all_users():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT user_id FROM user_balances")

    rows = cursor.fetchall()
    conn.close()

    return [row[0] for row in rows]
# =====================
# GET ALL LAB USERS
# =====================

def get_all_lab_users():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT user_id FROM user_labs")

    rows = cursor.fetchall()

    conn.close()

    return [row[0] for row in rows]

# =====================
# ADD LAB STORAGE
# =====================

def add_lab_storage(user_id: str, lab: str):

    labs = get_user_labs(user_id)

    if labs[f"{lab}_storage"] >= 10:
        return False

    labs[f"{lab}_storage"] += 1

    update_user_labs(user_id, labs)

    return True


def reset_all_balances():
    reset_all_economy()