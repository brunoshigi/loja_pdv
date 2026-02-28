"""
Banco de dados SQLite: conexão, criação de tabelas e migrações.
"""
import sqlite3
import os
from datetime import datetime
from resource_path import get_data_dir


DB_DIR = get_data_dir()
DB_PATH = os.path.join(DB_DIR, "loja_pdv.db")


def get_connection() -> sqlite3.Connection:
    """Retorna conexão com o banco, criando se necessário."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_database():
    """Cria as tabelas se não existirem."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS sellers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            name_key TEXT NOT NULL,
            emoji TEXT DEFAULT '🙂',
            shortcut INTEGER DEFAULT NULL,
            is_active INTEGER DEFAULT 1,
            is_favorite INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            updated_at TEXT DEFAULT (datetime('now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            seller_id INTEGER NOT NULL,
            payment_method TEXT NOT NULL,
            observation TEXT DEFAULT '',
            customer_name TEXT DEFAULT '',
            customer_cpf TEXT DEFAULT '',
            customer_phone TEXT DEFAULT '',
            status TEXT DEFAULT 'ativo',
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            updated_at TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (seller_id) REFERENCES sellers(id)
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entity TEXT NOT NULL,
            entity_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        );

        CREATE INDEX IF NOT EXISTS idx_sales_created_at ON sales(created_at);
        CREATE INDEX IF NOT EXISTS idx_sales_seller_id ON sales(seller_id);
        CREATE INDEX IF NOT EXISTS idx_sales_status ON sales(status);
        CREATE INDEX IF NOT EXISTS idx_sellers_name_key ON sellers(name_key);
        CREATE INDEX IF NOT EXISTS idx_sellers_is_active ON sellers(is_active);
    """)

    conn.commit()
    conn.close()


def check_db_status() -> bool:
    """Verifica se o banco está acessível."""
    try:
        conn = get_connection()
        conn.execute("SELECT 1")
        conn.close()
        return True
    except Exception:
        return False
