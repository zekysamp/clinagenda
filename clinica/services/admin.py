"""Administração: especialidades, médicos e indicadores (RF10–RF12)."""
import re
from datetime import date, datetime, time, timedelta

from ..db import IntegrityError
from ..repositories import consultas as consultas_repo
from ..repositories import especialidades as esp_repo
from ..repositories import medicos as medicos_repo
from ..repositories import usuarios as usuarios_repo
from . import ErroNegocio, agora
from .auth import EMAIL_RE, criar_usuario

STATUS = ("agendada", "realizada", "falta", "cancelada")


def criar_especialidade(nome):
    nome = (nome or "").strip()
    if len(nome) < 3:
        raise ErroNegocio("Informe o nome da especialidade.")
    try:
        return esp_repo.inserir(nome)
    except IntegrityError:
        raise ErroNegocio("Especialidade já cadastrada.")


def criar_medico(nome, email, senha, crm, especialidade_id):
    crm = (crm or "").strip().upper()
    if len((nome or "").strip()) < 3 or not EMAIL_RE.match((email or "").strip()):
        raise ErroNegocio("Informe nome e e-mail válidos.")
    if len(senha or "") < 6:
        raise ErroNegocio("A senha inicial deve ter pelo menos 6 caracteres.")
    if not re.fullmatch(r"\d{4,7}[-/ ]?[A-Z]{2}", crm):
        raise ErroNegocio("CRM inválido (ex.: 123456-SP).")
    if not esp_repo.buscar_por_id(especialidade_id):
        raise ErroNegocio("Selecione uma especialidade.")
    usuario_id = criar_usuario(nome, email, senha, "medico")
    try:
        return medicos_repo.inserir(usuario_id, crm, especialidade_id)
    except IntegrityError:
        usuarios_repo.remover(usuario_id)  # desfaz o usuário criado acima
        raise ErroNegocio("CRM já cadastrado.")


def indicadores():
    agora_ = agora()
    hoje = datetime.combine(agora_.date(), time.min)
    inicio_mes = hoje.replace(day=1)
    realizadas = consultas_repo.contar("realizada")
    faltas = consultas_repo.contar("falta")
    atendidas = realizadas + faltas
    return {
        "hoje": consultas_repo.contar(inicio=hoje, fim=hoje + timedelta(days=1)),
        "futuras": consultas_repo.contar("agendada", inicio=agora_),
        "canceladas_mes": consultas_repo.contar("cancelada", inicio=inicio_mes),
        "taxa_faltas": round(100 * faltas / atendidas, 1) if atendidas else 0.0,
        "pacientes": usuarios_repo.contar_pacientes(),
        "medicos": len(medicos_repo.listar()),
    }


def consultas_filtradas(dia: date | None, status: str | None):
    inicio = datetime.combine(dia, time.min) if dia else None
    fim = inicio + timedelta(days=1) if inicio else None
    return consultas_repo.listar_filtrado(inicio, fim, status if status in STATUS else None)
