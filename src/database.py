from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DB_NAME = str(BASE_DIR / "luh_salgados.db")


def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_NAME)


def init_db() -> None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS lancamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL,
                tipo TEXT NOT NULL CHECK(tipo IN ('Entrada', 'Saida')),
                categoria TEXT NOT NULL,
                descricao TEXT,
                valor REAL NOT NULL CHECK(valor > 0)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS meta_financeira (
                id INTEGER PRIMARY KEY CHECK(id = 1),
                nome_meta TEXT NOT NULL,
                valor_meta REAL NOT NULL CHECK(valor_meta > 0)
            )
        """)
        cur.execute("""
            INSERT OR IGNORE INTO meta_financeira (id, nome_meta, valor_meta)
            VALUES (1, 'Meta LuhSalgados', 3000.0)
        """)
        conn.commit()