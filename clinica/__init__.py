"""ClinAgenda — fábrica da aplicação Flask."""
from flask import Flask, render_template

from . import db, security
from .config import Config

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira",
        "sábado", "domingo"]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
STATUS_ROTULO = {"agendada": "Agendada", "realizada": "Realizada", "falta": "Falta",
                 "cancelada": "Cancelada"}


def create_app(overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)

    # Banco: cria schema e (opcionalmente) dados de demonstração
    db.init_schema(app)
    if app.config["SEED_DEMO"]:
        from .seed import seed_se_vazio
        with app.app_context():
            seed_se_vazio()
    app.teardown_appcontext(db.close_db)

    # Segurança transversal
    app.before_request(security.carregar_usuario)
    app.before_request(security.verificar_csrf)
    app.jinja_env.globals["csrf_token"] = security.gerar_csrf_token

    # Filtros de exibição em português
    from .services.auth import mascarar_cpf
    app.jinja_env.filters["data"] = lambda d: d.strftime("%d/%m/%Y")
    app.jinja_env.filters["hora"] = lambda d: d.strftime("%H:%M")
    app.jinja_env.filters["dia_semana"] = lambda d: DIAS[d.weekday()]
    app.jinja_env.filters["data_curta"] = lambda d: f"{d.day:02d} {MESES[d.month - 1]}"
    app.jinja_env.filters["status"] = lambda s: STATUS_ROTULO.get(s, s)
    app.jinja_env.filters["cpf"] = mascarar_cpf

    from .routes import admin, auth, medico, paciente, publico
    for modulo in (publico, auth, paciente, medico, admin):
        app.register_blueprint(modulo.bp)

    @app.errorhandler(403)
    def proibido(_e):
        return render_template("erro.html", codigo=403,
                               mensagem="Você não tem permissão para acessar esta página."), 403

    @app.errorhandler(404)
    def nao_encontrado(_e):
        return render_template("erro.html", codigo=404, mensagem="Página não encontrada."), 404

    @app.errorhandler(400)
    def requisicao_invalida(e):
        return render_template("erro.html", codigo=400,
                               mensagem=getattr(e, "description", "Requisição inválida.")), 400

    return app
