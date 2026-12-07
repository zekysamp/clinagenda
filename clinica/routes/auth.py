"""Cadastro, login e logout (RF01, RF02)."""
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from ..services import ErroNegocio
from ..services import auth as auth_service

bp = Blueprint("auth", __name__)

DESTINO_POR_PERFIL = {
    "paciente": "paciente.minhas_consultas",
    "medico": "medico.agenda",
    "admin": "admin.painel",
}


@bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        f = request.form
        try:
            auth_service.cadastrar_paciente(
                f.get("nome"), f.get("email"), f.get("cpf"), f.get("telefone"),
                f.get("senha"), f.get("confirmacao"),
            )
            flash("Cadastro realizado! Faça login para agendar.", "sucesso")
            return redirect(url_for("auth.login"))
        except ErroNegocio as e:
            flash(str(e), "erro")
    return render_template("auth/cadastro.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            usuario = auth_service.autenticar(request.form.get("email"), request.form.get("senha"))
        except ErroNegocio as e:
            flash(str(e), "erro")
            return render_template("auth/login.html"), 401
        csrf = session.get("_csrf")
        session.clear()  # evita fixação de sessão
        session["usuario_id"] = usuario["id"]
        if csrf:
            session["_csrf"] = csrf
        destino = request.args.get("next", "")
        if destino.startswith("/") and not destino.startswith("//"):
            return redirect(destino)
        return redirect(url_for(DESTINO_POR_PERFIL[usuario["perfil"]]))
    if g.usuario:
        return redirect(url_for(DESTINO_POR_PERFIL[g.usuario["perfil"]]))
    return render_template("auth/login.html")


@bp.post("/logout")
def logout():
    session.clear()
    flash("Você saiu do sistema.", "sucesso")
    return redirect(url_for("publico.inicio"))
