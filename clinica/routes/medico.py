"""Área do médico (RF08, RF09)."""
from datetime import timedelta

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..security import role_required
from ..services import ErroNegocio, NaoEncontrado, agora
from ..services import atendimento as svc
from . import data_do_parametro

bp = Blueprint("medico", __name__, url_prefix="/medico")


@bp.get("/agenda")
@role_required("medico")
def agenda():
    dia = data_do_parametro(request.args.get("data"), agora().date())
    try:
        medico, consultas = svc.agenda(g.usuario["id"], dia)
    except NaoEncontrado:
        abort(404)
    return render_template(
        "medico/agenda.html", medico=medico, consultas=consultas, dia=dia,
        anterior=dia - timedelta(days=1), proximo=dia + timedelta(days=1),
    )


@bp.post("/consultas/<int:consulta_id>/atendimento")
@role_required("medico")
def registrar(consulta_id):
    try:
        svc.registrar(g.usuario["id"], consulta_id, request.form.get("status"),
                      request.form.get("observacoes"))
        flash("Atendimento registrado.", "sucesso")
    except NaoEncontrado:
        abort(404)
    except ErroNegocio as e:
        flash(str(e), "erro")
    return redirect(url_for("medico.agenda", data=request.form.get("data", "")))
