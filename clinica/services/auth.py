"""Cadastro e autenticação (RF01, RF02, RN07)."""
import re

from werkzeug.security import check_password_hash, generate_password_hash

from ..db import IntegrityError
from ..repositories import usuarios as repo
from . import ErroNegocio

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def somente_digitos(valor: str) -> str:
    return re.sub(r"\D", "", valor or "")


def cpf_valido(cpf: str) -> bool:
    cpf = somente_digitos(cpf)
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for tamanho in (9, 10):
        soma = sum(int(cpf[i]) * (tamanho + 1 - i) for i in range(tamanho))
        digito = (soma * 10 % 11) % 10
        if digito != int(cpf[tamanho]):
            return False
    return True


def mascarar_cpf(cpf: str | None) -> str:
    """RNF09: exibe apenas os dígitos centrais."""
    if not cpf or len(cpf) != 11:
        return "—"
    return f"***.{cpf[3:6]}.{cpf[6:9]}-**"


def cadastrar_paciente(nome, email, cpf, telefone, senha, confirmacao):
    nome, email = (nome or "").strip(), (email or "").strip().lower()
    cpf, telefone = somente_digitos(cpf), somente_digitos(telefone)
    if len(nome) < 3:
        raise ErroNegocio("Informe o nome completo.")
    if not EMAIL_RE.match(email):
        raise ErroNegocio("E-mail inválido.")
    if not cpf_valido(cpf):
        raise ErroNegocio("CPF inválido.")
    if len(telefone) < 10:
        raise ErroNegocio("Telefone inválido (informe DDD + número).")
    if len(senha or "") < 6:
        raise ErroNegocio("A senha deve ter pelo menos 6 caracteres.")
    if senha != confirmacao:
        raise ErroNegocio("As senhas não conferem.")
    try:
        return repo.inserir(nome, email, generate_password_hash(senha), "paciente", cpf, telefone)
    except IntegrityError:
        raise ErroNegocio("E-mail ou CPF já cadastrado.")


def criar_usuario(nome, email, senha, perfil):
    """Usado pelo admin (médicos) e pelo seed."""
    try:
        return repo.inserir(nome.strip(), email.strip().lower(), generate_password_hash(senha), perfil)
    except IntegrityError:
        raise ErroNegocio("E-mail já cadastrado.")


def autenticar(email, senha):
    usuario = repo.buscar_por_email_com_senha((email or "").strip().lower())
    if not usuario or not check_password_hash(usuario["senha_hash"], senha or ""):
        raise ErroNegocio("E-mail ou senha inválidos.")
    usuario.pop("senha_hash")
    return usuario
