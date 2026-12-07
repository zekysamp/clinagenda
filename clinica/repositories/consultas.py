"""Repositório de consultas."""
from ..db import execute, query

_SELECT = (
    "SELECT c.id, c.paciente_id, c.medico_id, c.data_hora, c.status, c.observacoes, "
    "p.nome AS paciente, p.telefone AS paciente_telefone, "
    "u.nome AS medico, e.nome AS especialidade "
    "FROM consultas c "
    "JOIN usuarios p ON p.id = c.paciente_id "
    "JOIN medicos m ON m.id = c.medico_id "
    "JOIN usuarios u ON u.id = m.usuario_id "
    "JOIN especialidades e ON e.id = m.especialidade_id "
)


def buscar_por_id(cid):
    return query(_SELECT + "WHERE c.id = %s", (cid,), one=True)


def horarios_ocupados(medico_id, inicio, fim):
    rows = query(
        "SELECT data_hora FROM consultas WHERE medico_id = %s AND status = 'agendada' "
        "AND data_hora >= %s AND data_hora < %s",
        (medico_id, inicio, fim),
    )
    return {r["data_hora"] for r in rows}


def existe_ativa(campo, valor, data_hora):
    assert campo in ("medico_id", "paciente_id")
    return query(
        f"SELECT 1 AS x FROM consultas WHERE {campo} = %s AND data_hora = %s AND status = 'agendada'",
        (valor, data_hora),
        one=True,
    ) is not None


def inserir(paciente_id, medico_id, data_hora):
    return execute(
        "INSERT INTO consultas (paciente_id, medico_id, data_hora) VALUES (%s, %s, %s) RETURNING id",
        (paciente_id, medico_id, data_hora),
    )["id"]


def atualizar_status(cid, status, observacoes=None):
    execute(
        "UPDATE consultas SET status = %s, observacoes = COALESCE(%s, observacoes), "
        "atualizado_em = CURRENT_TIMESTAMP WHERE id = %s",
        (status, observacoes, cid),
    )


def listar_do_paciente(paciente_id):
    return query(_SELECT + "WHERE c.paciente_id = %s ORDER BY c.data_hora", (paciente_id,))


def listar_do_medico(medico_id, inicio, fim):
    return query(
        _SELECT + "WHERE c.medico_id = %s AND c.data_hora >= %s AND c.data_hora < %s "
        "ORDER BY c.data_hora",
        (medico_id, inicio, fim),
    )


def listar_filtrado(inicio=None, fim=None, status=None):
    sql, params = _SELECT + "WHERE 1 = 1 ", []
    if inicio and fim:
        sql += "AND c.data_hora >= %s AND c.data_hora < %s "
        params += [inicio, fim]
    if status:
        sql += "AND c.status = %s "
        params.append(status)
    return query(sql + "ORDER BY c.data_hora DESC LIMIT 200", tuple(params))


def contar(status=None, inicio=None, fim=None):
    sql, params = "SELECT COUNT(*) AS n FROM consultas WHERE 1 = 1 ", []
    if status:
        sql += "AND status = %s "
        params.append(status)
    if inicio:
        sql += "AND data_hora >= %s "
        params.append(inicio)
    if fim:
        sql += "AND data_hora < %s "
        params.append(fim)
    return query(sql, tuple(params), one=True)["n"]
