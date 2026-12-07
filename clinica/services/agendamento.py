"""Agendamento e cancelamento (RF04–RF07, RN01–RN05)."""
from datetime import date, datetime, time, timedelta

from ..db import IntegrityError
from ..repositories import consultas as consultas_repo
from ..repositories import medicos as medicos_repo
from . import ErroNegocio, NaoEncontrado, agora

DURACAO = timedelta(minutes=30)
TURNOS = ((time(8, 0), time(12, 0)), (time(13, 0), time(18, 0)))  # RN01
JANELA_DIAS = 60  # RN02
ANTECEDENCIA_CANCELAMENTO = timedelta(hours=2)  # RN05


def gerar_horarios(dia: date) -> list[datetime]:
    """Todos os horários de atendimento de um dia (RN01). Vazio em fins de semana."""
    if dia.weekday() >= 5:
        return []
    horarios = []
    for inicio, fim in TURNOS:
        h = datetime.combine(dia, inicio)
        while h + DURACAO <= datetime.combine(dia, fim):
            horarios.append(h)
            h += DURACAO
    return horarios


def dentro_da_janela(data_hora: datetime) -> bool:
    """RN02: não no passado e no máximo 60 dias à frente."""
    agora_ = agora()
    return agora_ < data_hora <= agora_ + timedelta(days=JANELA_DIAS)


def obter_medico(medico_id):
    medico = medicos_repo.buscar_por_id(medico_id)
    if not medico:
        raise NaoEncontrado("Médico não encontrado.")
    return medico


def horarios_disponiveis(medico_id, dia: date):
    """Retorna (lista de horários livres, mensagem informativa ou None)."""
    obter_medico(medico_id)
    todos = gerar_horarios(dia)
    if not todos:
        return [], "A clínica não atende nesta data (somente segunda a sexta)."
    inicio = datetime.combine(dia, time.min)
    ocupados = consultas_repo.horarios_ocupados(medico_id, inicio, inicio + timedelta(days=1))
    livres = [h for h in todos if h not in ocupados and dentro_da_janela(h)]
    if not livres:
        return [], "Não há horários livres nesta data. Escolha outro dia."
    return livres, None


def agendar(paciente_id, medico_id, data_hora_txt):
    obter_medico(medico_id)
    try:
        data_hora = datetime.strptime(data_hora_txt, "%Y-%m-%dT%H:%M")
    except (TypeError, ValueError):
        raise ErroNegocio("Horário inválido.")
    if data_hora not in gerar_horarios(data_hora.date()):
        raise ErroNegocio("Horário fora do expediente da clínica.")
    if not dentro_da_janela(data_hora):
        raise ErroNegocio("Só é possível agendar a partir de agora e em até 60 dias.")
    if consultas_repo.existe_ativa("medico_id", medico_id, data_hora):
        raise ErroNegocio("Horário indisponível. Escolha outro horário.")
    if consultas_repo.existe_ativa("paciente_id", paciente_id, data_hora):
        raise ErroNegocio("Você já tem uma consulta neste horário.")
    try:
        return consultas_repo.inserir(paciente_id, medico_id, data_hora)
    except IntegrityError:  # corrida entre dois pacientes: o índice único do banco decide (RN03)
        raise ErroNegocio("Horário indisponível. Escolha outro horário.")


def minhas_consultas(paciente_id):
    agora_ = agora()
    todas = consultas_repo.listar_do_paciente(paciente_id)
    proximas = [c for c in todas if c["status"] == "agendada" and c["data_hora"] >= agora_]
    historico = [c for c in todas if c not in proximas]
    historico.sort(key=lambda c: c["data_hora"], reverse=True)
    for c in proximas:
        c["pode_cancelar"] = c["data_hora"] - agora_ >= ANTECEDENCIA_CANCELAMENTO
    return proximas, historico


def cancelar(paciente_id, consulta_id):
    consulta = consultas_repo.buscar_por_id(consulta_id)
    if not consulta or consulta["paciente_id"] != paciente_id:
        raise NaoEncontrado("Consulta não encontrada.")
    if consulta["status"] != "agendada":
        raise ErroNegocio("Esta consulta não pode mais ser cancelada.")
    if consulta["data_hora"] - agora() < ANTECEDENCIA_CANCELAMENTO:
        raise ErroNegocio("O cancelamento só é permitido até 2 horas antes da consulta.")
    consultas_repo.atualizar_status(consulta_id, "cancelada")
