"""Testes derivados dos cenários Dado/Quando/Então de specs/02-spec.md (seção 6)."""
from datetime import datetime

from clinica.db import query
from conftest import csrf, login, post


def texto(resp):
    return resp.get_data(as_text=True)


def cadastro(client, **campos):
    dados = {"nome": "Paula Lima", "email": "paula@t.com", "cpf": "111.444.777-35",
             "telefone": "11999998888", "senha": "segredo1", "confirmacao": "segredo1"}
    dados.update(campos)
    dados["csrf_token"] = csrf(client, "/cadastro")
    return client.post("/cadastro", data=dados, follow_redirects=True)


# ---------------- F1 — Cadastro e login ----------------
def test_1_1_cadastro_valido(client, app):
    r = cadastro(client)
    assert "Cadastro realizado" in texto(r)
    with app.app_context():
        u = query("SELECT perfil, senha_hash FROM usuarios WHERE email = %s", ("paula@t.com",), one=True)
    assert u["perfil"] == "paciente"
    assert u["senha_hash"] != "segredo1"  # RNF01: senha nunca em texto puro


def test_1_2_email_ou_cpf_repetido(client, app):
    r = cadastro(client, email="mariana@t.com")
    assert "E-mail ou CPF já cadastrado" in texto(r)
    r = cadastro(client, cpf="529.982.247-25")
    assert "E-mail ou CPF já cadastrado" in texto(r)


def test_1_3_cpf_invalido(client):
    assert "CPF inválido" in texto(cadastro(client, cpf="123.456.789-00"))


def test_1_4_login_redireciona_por_perfil(client):
    assert login(client, "mariana@t.com", "paciente123").headers["Location"] == "/minhas-consultas"
    client.post("/logout", data={"csrf_token": csrf(client, "/")})
    assert login(client, "ricardo@t.com", "medico123").headers["Location"] == "/medico/agenda"
    client.post("/logout", data={"csrf_token": csrf(client, "/")})
    assert login(client, "admin@t.com", "admin123").headers["Location"] == "/admin"


def test_1_5_senha_errada(client):
    r = login(client, "mariana@t.com", "errada")
    assert r.status_code == 401 and "E-mail ou senha inválidos" in texto(r)


def test_csrf_obrigatorio(client):
    r = client.post("/login", data={"email": "mariana@t.com", "senha": "paciente123"})
    assert r.status_code == 400  # RNF03


# ---------------- F2 — Agendamento ----------------
def test_2_1_horarios_livres_excluem_ocupados(client):
    login(client, "lucas@t.com", "paciente123")
    post(client, "/agendar/1", {"data_hora": "2026-12-08T09:00"})
    client.post("/logout", data={"csrf_token": csrf(client, "/")})
    login(client, "mariana@t.com", "paciente123")
    html = texto(client.get("/agendar/1?data=2026-12-08"))
    assert 'value="2026-12-08T09:00"' not in html
    assert 'value="2026-12-08T08:00"' in html and 'value="2026-12-08T17:30"' in html
    assert 'value="2026-12-08T12:00"' not in html  # intervalo de almoço (RN01)


def test_2_2_fim_de_semana(client):
    login(client, "mariana@t.com", "paciente123")
    html = texto(client.get("/agendar/1?data=2026-12-12"))  # sábado
    assert "A clínica não atende nesta data" in html


def test_2_3_agendamento_com_sucesso(client):
    login(client, "mariana@t.com", "paciente123")
    r = post(client, "/agendar/1", {"data_hora": "2026-12-08T14:30"})
    html = texto(r)
    assert "Consulta agendada com sucesso" in html and "Dr. Ricardo" in html


def test_2_4_conflito_de_horario(client, app):
    login(client, "lucas@t.com", "paciente123")
    post(client, "/agendar/1", {"data_hora": "2026-12-08T10:00"})
    client.post("/logout", data={"csrf_token": csrf(client, "/")})
    login(client, "mariana@t.com", "paciente123")
    r = post(client, "/agendar/1", {"data_hora": "2026-12-08T10:00"})
    assert "Horário indisponível" in texto(r)
    with app.app_context():
        n = query("SELECT COUNT(*) AS n FROM consultas WHERE medico_id = 1", one=True)["n"]
    assert n == 1


def test_2_4_indice_unico_do_banco_bloqueia_corrida(app):
    """Mesmo que o serviço falhe, o índice único parcial impede duplicidade (RN03)."""
    from clinica.db import IntegrityError, execute
    import pytest
    with app.app_context():
        execute("INSERT INTO consultas (paciente_id, medico_id, data_hora) VALUES (4, 1, %s)",
                (datetime(2026, 12, 9, 8, 0),))
        with pytest.raises(IntegrityError):
            execute("INSERT INTO consultas (paciente_id, medico_id, data_hora) VALUES (5, 1, %s)",
                    (datetime(2026, 12, 9, 8, 0),))


def test_2_4_paciente_nao_tem_duas_consultas_no_mesmo_horario(client):
    login(client, "mariana@t.com", "paciente123")
    post(client, "/agendar/1", {"data_hora": "2026-12-08T11:00"})
    r = post(client, "/agendar/2", {"data_hora": "2026-12-08T11:00"})
    assert "Você já tem uma consulta neste horário" in texto(r)


def test_2_5_passado_e_fora_da_janela(client):
    login(client, "mariana@t.com", "paciente123")
    assert "Só é possível agendar" in texto(post(client, "/agendar/1", {"data_hora": "2026-12-07T09:00"}))
    assert "Só é possível agendar" in texto(post(client, "/agendar/1", {"data_hora": "2027-03-01T09:00"}))
    assert "fora do expediente" in texto(post(client, "/agendar/1", {"data_hora": "2026-12-08T07:00"}))


def test_2_6_nao_autenticado_vai_para_login(client):
    r = client.get("/agendar/1")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


# ---------------- F3 — Minhas consultas e cancelamento ----------------
def test_3_1_paciente_ve_apenas_as_proprias(client):
    login(client, "lucas@t.com", "paciente123")
    post(client, "/agendar/2", {"data_hora": "2026-12-10T15:00"})
    client.post("/logout", data={"csrf_token": csrf(client, "/")})
    login(client, "mariana@t.com", "paciente123")
    post(client, "/agendar/1", {"data_hora": "2026-12-08T09:00"})
    html = texto(client.get("/minhas-consultas"))
    assert "Dr. Ricardo" in html and "Dra. Ana" not in html


def test_3_2_cancelar_libera_horario(client):
    login(client, "mariana@t.com", "paciente123")
    post(client, "/agendar/1", {"data_hora": "2026-12-08T09:00"})
    r = post(client, "/consultas/1/cancelar")
    assert "Consulta cancelada" in texto(r)
    assert 'value="2026-12-08T09:00"' in texto(client.get("/agendar/1?data=2026-12-08"))


def test_3_3_cancelar_com_menos_de_2h(client, app):
    from clinica.db import execute
    with app.app_context():  # consulta às 11:00 de hoje (agora = 10:00)
        execute("INSERT INTO consultas (paciente_id, medico_id, data_hora) VALUES (4, 1, %s)",
                (datetime(2026, 12, 7, 11, 0),))
    login(client, "mariana@t.com", "paciente123")
    assert "até 2 horas antes" in texto(post(client, "/consultas/1/cancelar"))


def test_3_4_cancelar_consulta_de_outro_paciente(client):
    login(client, "lucas@t.com", "paciente123")
    post(client, "/agendar/1", {"data_hora": "2026-12-08T09:00"})
    client.post("/logout", data={"csrf_token": csrf(client, "/")})
    login(client, "mariana@t.com", "paciente123")
    assert post(client, "/consultas/1/cancelar", follow=False).status_code == 404


# ---------------- F4 — Agenda do médico ----------------
def _consulta_hoje(app, hora, medico=1):
    from clinica.db import execute
    with app.app_context():
        execute("INSERT INTO consultas (paciente_id, medico_id, data_hora) VALUES (4, %s, %s)",
                (medico, datetime(2026, 12, 7, hora, 0)))


def test_4_1_agenda_do_dia(client, app):
    _consulta_hoje(app, 9)
    _consulta_hoje(app, 15)
    login(client, "ricardo@t.com", "medico123")
    html = texto(client.get("/medico/agenda?data=2026-12-07"))
    assert html.index("09:00") < html.index("15:00") and "Mariana Alves" in html


def test_4_2_registrar_realizada(client, app):
    _consulta_hoje(app, 9)
    login(client, "ricardo@t.com", "medico123")
    r = post(client, "/medico/consultas/1/atendimento", {"status": "realizada", "observacoes": "Retorno em 30 dias"})
    assert "Atendimento registrado" in texto(r)
    with app.app_context():
        c = query("SELECT status, observacoes FROM consultas WHERE id = 1", one=True)
    assert c == {"status": "realizada", "observacoes": "Retorno em 30 dias"}


def test_4_3_registrar_antes_do_horario_ou_de_outro_medico(client, app):
    _consulta_hoje(app, 15)          # futura
    _consulta_hoje(app, 9, medico=2)  # de outro médico
    login(client, "ricardo@t.com", "medico123")
    assert "a partir do horário" in texto(post(client, "/medico/consultas/1/atendimento", {"status": "falta"}))
    assert post(client, "/medico/consultas/2/atendimento", {"status": "falta"}, follow=False).status_code == 404


# ---------------- F5 — Administração ----------------
def test_5_1_especialidade_repetida(client):
    login(client, "admin@t.com", "admin123")
    assert "Especialidade cadastrada" in texto(post(client, "/admin/especialidades", {"nome": "Pediatria"}))
    assert "já cadastrada" in texto(post(client, "/admin/especialidades", {"nome": "Pediatria"}))


def test_5_2_cadastrar_medico_aparece_na_lista_publica(client):
    login(client, "admin@t.com", "admin123")
    r = post(client, "/admin/medicos", {"nome": "Dr. Paulo Mendes", "email": "paulo@t.com",
                                        "senha": "medico123", "crm": "345678-SP", "especialidade_id": "1"})
    assert "Médico cadastrado" in texto(r)
    assert "Dr. Paulo Mendes" in texto(client.get("/medicos"))


def test_5_3_painel_indicadores(client, app):
    _consulta_hoje(app, 9)
    login(client, "ricardo@t.com", "medico123")
    post(client, "/medico/consultas/1/atendimento", {"status": "falta"})
    client.post("/logout", data={"csrf_token": csrf(client, "/")})
    login(client, "admin@t.com", "admin123")
    html = texto(client.get("/admin"))
    assert "Consultas hoje" in html and "100.0%" in html


def test_5_4_acesso_admin_negado(client):
    login(client, "mariana@t.com", "paciente123")
    assert client.get("/admin").status_code == 403
    assert client.get("/medico/agenda").status_code == 403


def test_rnf09_cpf_mascarado():
    from clinica.services.auth import mascarar_cpf
    assert mascarar_cpf("52998224725") == "***.982.247-**"
