"""Camada de serviços: regras de negócio (RN01–RN08)."""
from datetime import datetime
from zoneinfo import ZoneInfo

FUSO = ZoneInfo("America/Sao_Paulo")


class ErroNegocio(Exception):
    """Violação de regra de negócio; a mensagem é exibida ao usuário."""


class NaoEncontrado(ErroNegocio):
    """Recurso inexistente ou que não pertence ao usuário (vira 404)."""


def agora() -> datetime:
    """Horário atual de Brasília, sem tzinfo (o banco guarda horário local)."""
    return datetime.now(FUSO).replace(tzinfo=None, microsecond=0)
