"""Páginas públicas (RF03, RNF07)."""
from flask import Blueprint, render_template, request

from ..repositories import especialidades as esp_repo
from ..repositories import medicos as medicos_repo

bp = Blueprint("publico", __name__)


@bp.get("/")
def inicio():
    return render_template("index.html", especialidades=esp_repo.listar())


@bp.get("/medicos")
def medicos():
    esp_id = request.args.get("especialidade", type=int)
    return render_template(
        "medicos.html",
        medicos=medicos_repo.listar(esp_id),
        especialidades=esp_repo.listar(),
        selecionada=esp_id,
    )


@bp.get("/health")
def health():
    from ..db import query
    query("SELECT 1 AS ok", one=True)
    return {"status": "ok"}
