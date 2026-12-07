"""Acesso ao banco de dados.

Produção: PostgreSQL via psycopg 3 (DATABASE_URL = postgresql://...).
Desenvolvimento/testes: SQLite (DATABASE_URL = sqlite:///arquivo.db), com o mesmo SQL.
Os repositórios escrevem SQL com placeholders %s; aqui eles são adaptados ao driver.
"""
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import current_app, g

SCHEMA_PATH = Path(__file__).with_name("schema.sql")

# ---- exceções de integridade dos dois drivers, unificadas -------------------
_integrity = [sqlite3.IntegrityError]
try:  # psycopg só é necessário em produção
    import psycopg
    from psycopg.rows import dict_row

    _integrity.append(psycopg.errors.IntegrityError)
except ImportError:  # pragma: no cover
    psycopg = None
IntegrityError = tuple(_integrity)

# SQLite: converter TIMESTAMP <-> datetime explicitamente
sqlite3.register_adapter(datetime, lambda d: d.strftime("%Y-%m-%d %H:%M:%S"))
sqlite3.register_converter(
    "TIMESTAMP", lambda b: datetime.fromisoformat(b.decode().replace("T", " ")[:19])
)


def _is_postgres(url: str) -> bool:
    return url.startswith(("postgres://", "postgresql://"))


def _connect(url: str):
    if _is_postgres(url):
        if psycopg is None:
            raise RuntimeError("Instale psycopg[binary] para usar PostgreSQL.")
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        return psycopg.connect(url, row_factory=dict_row)
    path = url.replace("sqlite:///", "", 1)
    conn = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    if "db" not in g:
        g.db = _connect(current_app.config["DATABASE_URL"])
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def _adapt(sql: str) -> str:
    if _is_postgres(current_app.config["DATABASE_URL"]):
        return sql
    return sql.replace("%s", "?")


def _as_dict(row):
    if row is None:
        return None
    return dict(row)


def query(sql: str, params=(), one: bool = False):
    """SELECT: retorna lista de dicts (ou um dict/None se one=True)."""
    cur = get_db().cursor()
    cur.execute(_adapt(sql), params)
    rows = cur.fetchall()
    cur.close()
    rows = [_as_dict(r) for r in rows]
    return (rows[0] if rows else None) if one else rows


def execute(sql: str, params=()):
    """INSERT/UPDATE/DELETE com commit. Se houver RETURNING, devolve a 1ª linha."""
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(_adapt(sql), params)
        row = cur.fetchone() if "RETURNING" in sql.upper() else None
        conn.commit()
        return _as_dict(row)
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def init_schema(app):
    """Cria as tabelas se ainda não existirem (Render gratuito não oferece shell)."""
    url = app.config["DATABASE_URL"]
    ddl = SCHEMA_PATH.read_text(encoding="utf-8")
    conn = _connect(url)
    try:
        if _is_postgres(url):
            with conn.cursor() as cur:
                cur.execute(ddl)
            conn.commit()
        else:
            conn.executescript(
                ddl.replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
            )
            conn.commit()
    finally:
        conn.close()
