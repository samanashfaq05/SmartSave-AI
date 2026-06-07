import sqlite3
import os
from datetime import datetime

DB_PATH = "smartsave.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT NOT NULL,
            age       INTEGER,
            occupation TEXT,
            income    REAL NOT NULL,
            goal_name TEXT,
            goal_amount REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            category   TEXT NOT NULL,
            amount     REAL NOT NULL,
            date       TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS goals (
            goal_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            goal_name       TEXT NOT NULL,
            target_amount   REAL NOT NULL,
            current_savings REAL DEFAULT 0,
            created_at      TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS monthly_reports (
            report_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            month       TEXT NOT NULL,
            income      REAL,
            total_expense REAL,
            savings     REAL,
            health_score INTEGER,
            risk_level  TEXT,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    conn.commit()
    conn.close()

def save_user(name, age, occupation, income, goal_name="", goal_amount=0):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO users (name, age, occupation, income, goal_name, goal_amount)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, age, occupation, income, goal_name, goal_amount))
    user_id = c.lastrowid
    conn.commit()
    conn.close()
    return user_id

def get_user(user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def save_expenses(user_id, expenses_dict):
    conn = get_connection()
    c = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    c.execute("DELETE FROM expenses WHERE user_id = ? AND date = ?", (user_id, today))
    for category, amount in expenses_dict.items():
        if amount > 0:
            c.execute("""
                INSERT INTO expenses (user_id, category, amount, date)
                VALUES (?, ?, ?, ?)
            """, (user_id, category, amount, today))
    conn.commit()
    conn.close()

def get_expenses(user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT category, SUM(amount) as amount
        FROM expenses WHERE user_id = ?
        GROUP BY category
    """, (user_id,))
    rows = c.fetchall()
    conn.close()
    return {r["category"]: r["amount"] for r in rows}

def save_goal(user_id, goal_name, target_amount, current_savings):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO goals (user_id, goal_name, target_amount, current_savings)
        VALUES (?, ?, ?, ?)
    """, (user_id, goal_name, target_amount, current_savings))
    conn.commit()
    conn.close()

def get_goals(user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM goals WHERE user_id = ?", (user_id,))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def save_report(user_id, month, income, total_expense, savings, health_score, risk_level):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO monthly_reports (user_id, month, income, total_expense, savings, health_score, risk_level)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, month, income, total_expense, savings, health_score, risk_level))
    conn.commit()
    conn.close()

def get_all_users():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]
