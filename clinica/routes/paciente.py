"""Área do paciente (RF04–RF07)."""
from datetime import timedelta

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..security import role_required
from ..services import ErroNegocio, NaoEncontrado, agora
from ..services import agendamento as svc
from . import data_do_parametro

bp = Blueprint("paciente", __name__)


@bp.get("/agendar/<int:medico_id>")
@role_required("paciente")
def agendar_form(medico_id):
    hoje = agora().date()
    dia = data_do_parametro(request.args.get("data"), hoje)
    try:
        medico = svc.obter_medico(medico_id)
        horarios, mensagem = svc.horarios_disponiveis(medico_id, dia)
    except NaoEncontrado:
        abort(404)
    return render_template(
        "paciente/agendar.html", medico=medico, dia=dia, horarios=horarios, mensagem=mensagem,
        data_min=hoje, data_max=hoje + timedelta(days=svc.JANELA_DIAS),
    )


@bp.post("/agendar/<int:medico_id>")
@role_required("paciente")
def agendar(medico_id):
    data_hora = request.form.get("data_hora", "")
    try:
        svc.agendar(g.usuario["id"], medico_id, data_hora)
        flash("Consulta agendada com sucesso!", "sucesso")
        return redirect(url_for("paciente.minhas_consultas"))
    except NaoEncontrado:
        abort(404)
    except ErroNegocio as e:
        flash(str(e), "erro")
        return redirect(url_for("paciente.agendar_form", medico_id=medico_id, data=data_hora[:10]))


@bp.get("/minhas-consultas")
@role_required("paciente")
def minhas_consultas():
    proximas, historico = svc.minhas_consultas(g.usuario["id"])
    return render_template("paciente/minhas_consultas.html", proximas=proximas, historico=historico)


@bp.post("/consultas/<int:consulta_id>/cancelar")
@role_required("paciente")
def cancelar(consulta_id):
    try:
        svc.cancelar(g.usuario["id"], consulta_id)
        flash("Consulta cancelada. O horário foi liberado.", "sucesso")
    except NaoEncontrado:
        abort(404)
    except ErroNegocio as e:
        flash(str(e), "erro")
    return redirect(url_for("paciente.minhas_consultas"))
