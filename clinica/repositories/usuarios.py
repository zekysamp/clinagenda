"""Repositório de usuários (somente SQL, sem regra de negócio)."""
from ..db import execute, query

_CAMPOS = "id, nome, email, perfil, cpf, telefone, criado_em"


def buscar_por_id(uid):
    return query(f"SELECT {_CAMPOS} FROM usuarios WHERE id = %s", (uid,), one=True)


def buscar_por_email_com_senha(email):
    return query(f"SELECT {_CAMPOS}, senha_hash FROM usuarios WHERE email = %s", (email,), one=True)


def inserir(nome, email, senha_hash, perfil, cpf=None, telefone=None):
    return execute(
        "INSERT INTO usuarios (nome, email, senha_hash, perfil, cpf, telefone) "
        "VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
        (nome, email, senha_hash, perfil, cpf, telefone),
    )["id"]


def contar():
    return query("SELECT COUNT(*) AS n FROM usuarios", one=True)["n"]


def contar_pacientes():
    return query("SELECT COUNT(*) AS n FROM usuarios WHERE perfil = 'paciente'", one=True)["n"]


def remover(uid):
    execute("DELETE FROM usuarios WHERE id = %s", (uid,))
