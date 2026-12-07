"""Segurança transversal: CSRF (RNF03), autenticação e autorização por perfil (RNF02)."""
import secrets
from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for

from .repositories import usuarios as usuarios_repo


def gerar_csrf_token() -> str:
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def verificar_csrf():
    if request.method == "POST":
        enviado = request.form.get("csrf_token", "")
        esperado = session.get("_csrf", "")
        if not esperado or not secrets.compare_digest(enviado, esperado):
            abort(400, description="Token CSRF inválido ou ausente.")


def carregar_usuario():
    uid = session.get("usuario_id")
    g.usuario = usuarios_repo.buscar_por_id(uid) if uid else None


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.get("usuario") is None:
            flash("Faça login para continuar.", "aviso")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapper


def role_required(*perfis):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if g.usuario["perfil"] not in perfis:
                abort(403)
            return view(*args, **kwargs)

        return wrapper

    return decorator
