"""Camada de apresentação: blueprints Flask."""
from datetime import date


def data_do_parametro(valor, padrao: date) -> date:
    try:
        return date.fromisoformat(valor) if valor else padrao
    except ValueError:
        return padrao
