"""Configuração lida de variáveis de ambiente (RNF10 — padrão 12-factor)."""
import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-inseguro-troque-em-producao")
    # Ex.: postgresql://usuario:senha@host:5432/clinagenda (Render fornece automaticamente)
    # Sem DATABASE_URL, usa SQLite local apenas para desenvolvimento/testes.
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///clinagenda_dev.db")
    SEED_DEMO = os.environ.get("SEED_DEMO", "1") == "1"
    TIMEZONE = "America/Sao_Paulo"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
    TESTING = False
