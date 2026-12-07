"""Repositório de especialidades."""
from ..db import execute, query


def listar():
    return query(
        "SELECT e.id, e.nome, COUNT(m.id) AS total_medicos "
        "FROM especialidades e LEFT JOIN medicos m ON m.especialidade_id = e.id "
        "GROUP BY e.id, e.nome ORDER BY e.nome"
    )


def buscar_por_id(eid):
    return query("SELECT id, nome FROM especialidades WHERE id = %s", (eid,), one=True)


def inserir(nome):
    return execute("INSERT INTO especialidades (nome) VALUES (%s) RETURNING id", (nome,))["id"]
