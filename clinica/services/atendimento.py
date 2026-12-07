"""Agenda do médico e registro de atendimento (RF08, RF09, RN06, RN08)."""
from datetime import date, datetime, time, timedelta

from ..repositories import consultas as consultas_repo
from ..repositories import medicos as medicos_repo
from . import ErroNegocio, NaoEncontrado, agora

STATUS_FINAIS = ("realizada", "falta")


def medico_do_usuario(usuario_id):
    medico = medicos_repo.buscar_por_usuario(usuario_id)
    if not medico:
        raise NaoEncontrado("Cadastro de médico não encontrado.")
    return medico


def agenda(usuario_id, dia: date):
    medico = medico_do_usuario(usuario_id)
    inicio = datetime.combine(dia, time.min)
    consultas = consultas_repo.listar_do_medico(medico["id"], inicio, inicio + timedelta(days=1))
    agora_ = agora()
    for c in consultas:
        c["pode_registrar"] = c["status"] == "agendada" and c["data_hora"] <= agora_
    return medico, consultas


def registrar(usuario_id, consulta_id, status, observacoes):
    medico = medico_do_usuario(usuario_id)
    consulta = consultas_repo.buscar_por_id(consulta_id)
    if not consulta or consulta["medico_id"] != medico["id"]:
        raise NaoEncontrado("Consulta não encontrada.")
    if status not in STATUS_FINAIS:
        raise ErroNegocio("Status inválido.")
    if consulta["status"] != "agendada":
        raise ErroNegocio("O atendimento desta consulta já foi registrado ou ela foi cancelada.")
    if consulta["data_hora"] > agora():
        raise ErroNegocio("O atendimento só pode ser registrado a partir do horário da consulta.")
    consultas_repo.atualizar_status(consulta_id, status, (observacoes or "").strip() or None)
