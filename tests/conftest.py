"""Fixtures: banco SQLite temporário por teste e relógio fixo (segunda, 07/12/2026 10:00)."""
import re
from datetime import datetime

import pytest

from clinica import create_app
from clinica.services import admin as admin_svc
from clinica.services import auth as auth_svc

# IDs: 1 admin, 2 Dr. Ricardo (usuário), 3 Dra. Ana, 4 Mariana, 5 Lucas | médicos: 1 Ricardo, 2 Ana
AGORA = datetime(2026, 12, 7, 10, 0)  # segunda-feira


@pytest.fixture
def app(tmp_path, monkeypatch):
    for modulo in ("agendamento", "atendimento", "admin"):
        monkeypatch.setattr(f"clinica.services.{modulo}.agora", lambda: AGORA)
    app = create_app({"TESTING": True, "SEED_DEMO": False,
                      "DATABASE_URL": f"sqlite:///{tmp_path / 'teste.db'}"})
    with app.app_context():
        auth_svc.criar_usuario("Admin", "admin@t.com", "admin123", "admin")
        admin_svc.criar_especialidade("Cardiologia")
        admin_svc.criar_medico("Dr. Ricardo", "ricardo@t.com", "medico123", "123456-SP", 1)
        admin_svc.criar_medico("Dra. Ana", "ana@t.com", "medico123", "234567-SP", 1)
        auth_svc.cadastrar_paciente("Mariana Alves", "mariana@t.com", "529.982.247-25",
                                    "11987654321", "paciente123", "paciente123")
        auth_svc.cadastrar_paciente("Lucas Martins", "lucas@t.com", "390.533.447-05",
                                    "11955554444", "paciente123", "paciente123")
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def csrf(client, url="/login"):
    html = client.get(url).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def login(client, email, senha):
    token = csrf(client)
    return client.post("/login", data={"email": email, "senha": senha, "csrf_token": token})


def post(client, url, data=None, follow=True):
    data = dict(data or {})
    data["csrf_token"] = csrf(client, "/")
    return client.post(url, data=data, follow_redirects=follow)
