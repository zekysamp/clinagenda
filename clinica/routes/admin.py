"""Área administrativa (RF10–RF12)."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..repositories import especialidades as esp_repo
from ..repositories import medicos as medicos_repo
from ..security import role_required
from ..services import ErroNegocio
from ..services import admin as svc
from . import data_do_parametro

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("")
@role_required("admin")
def painel():
    return render_template("admin/painel.html", ind=svc.indicadores())


@bp.route("/especialidades", methods=["GET", "POST"])
@role_required("admin")
def especialidades():
    if request.method == "POST":
        try:
            svc.criar_especialidade(request.form.get("nome"))
            flash("Especialidade cadastrada.", "sucesso")
            return redirect(url_for("admin.especialidades"))
        except ErroNegocio as e:
            flash(str(e), "erro")
    return render_template("admin/especialidades.html", especialidades=esp_repo.listar())


@bp.route("/medicos", methods=["GET", "POST"])
@role_required("admin")
def medicos():
    if request.method == "POST":
        f = request.form
        try:
            svc.criar_medico(f.get("nome"), f.get("email"), f.get("senha"), f.get("crm"),
                             f.get("especialidade_id", type=int))
            flash("Médico cadastrado.", "sucesso")
            return redirect(url_for("admin.medicos"))
        except ErroNegocio as e:
            flash(str(e), "erro")
    return render_template("admin/medicos.html", medicos=medicos_repo.listar(),
                           especialidades=esp_repo.listar())


@bp.get("/consultas")
@role_required("admin")
def consultas():
    dia = data_do_parametro(request.args.get("data"), None)
    status = request.args.get("status") or None
    return render_template("admin/consultas.html", consultas=svc.consultas_filtradas(dia, status),
                           dia=dia, status=status, todos_status=svc.STATUS)
