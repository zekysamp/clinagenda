"""Repositório de médicos."""
from ..db import execute, query

_SELECT = (
    "SELECT m.id, m.crm, m.usuario_id, m.especialidade_id, u.nome, u.email, "
    "e.nome AS especialidade "
    "FROM medicos m JOIN usuarios u ON u.id = m.usuario_id "
    "JOIN especialidades e ON e.id = m.especialidade_id "
)


def listar(especialidade_id=None):
    if especialidade_id:
        return query(_SELECT + "WHERE m.especialidade_id = %s ORDER BY u.nome", (especialidade_id,))
    return query(_SELECT + "ORDER BY e.nome, u.nome")


def buscar_por_id(mid):
    return query(_SELECT + "WHERE m.id = %s", (mid,), one=True)


def buscar_por_usuario(usuario_id):
    return query(_SELECT + "WHERE m.usuario_id = %s", (usuario_id,), one=True)


def inserir(usuario_id, crm, especialidade_id):
    return execute(
        "INSERT INTO medicos (usuario_id, crm, especialidade_id) VALUES (%s, %s, %s) RETURNING id",
        (usuario_id, crm, especialidade_id),
    )["id"]
