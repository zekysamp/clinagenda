"""Dados de demonstração (inseridos apenas se o banco estiver vazio)."""
from datetime import datetime, time, timedelta

from .db import execute
from .repositories import especialidades as esp_repo
from .repositories import medicos as medicos_repo
from .repositories import usuarios as usuarios_repo
from .services import agora
from .services.agendamento import gerar_horarios
from .services.auth import criar_usuario
from werkzeug.security import generate_password_hash

ESPECIALIDADES = ["Cardiologia", "Clínica Geral", "Dermatologia", "Ortopedia", "Pediatria"]
MEDICOS = [
    ("Dr. Ricardo Lima", "ricardo@clinagenda.com", "123456-SP", "Cardiologia"),
    ("Dra. Ana Souza", "ana@clinagenda.com", "234567-SP", "Dermatologia"),
    ("Dr. Paulo Mendes", "paulo@clinagenda.com", "345678-SP", "Ortopedia"),
    ("Dra. Carla Nunes", "carla@clinagenda.com", "456789-SP", "Pediatria"),
    ("Dr. João Pereira", "joao@clinagenda.com", "567890-SP", "Clínica Geral"),
    ("Dra. Beatriz Rocha", "beatriz@clinagenda.com", "678901-SP", "Cardiologia"),
]
PACIENTES = [
    ("Mariana Alves", "mariana@email.com", "52998224725", "11987654321"),
    ("Antônio Ferreira", "antonio@email.com", "11144477735", "11912345678"),
    ("Lucas Martins", "lucas@email.com", "39053344705", "11955554444"),
]


def _dias_uteis(a_partir, quantidade, passo=1):
    dias, d = [], a_partir
    while len(dias) < quantidade:
        d += timedelta(days=passo)
        if d.weekday() < 5:
            dias.append(d)
    return dias


def seed_se_vazio():
    if usuarios_repo.contar() > 0:
        return
    criar_usuario("Juliana Costa (Recepção)", "admin@clinagenda.com", "admin123", "admin")
    esp = {nome: esp_repo.inserir(nome) for nome in ESPECIALIDADES}
    medicos = []
    for nome, email, crm, especialidade in MEDICOS:
        uid = criar_usuario(nome, email, "medico123", "medico")
        medicos.append(medicos_repo.inserir(uid, crm, esp[especialidade]))
    pacientes = [
        usuarios_repo.inserir(n, e, generate_password_hash("paciente123"), "paciente", c, t)
        for n, e, c, t in PACIENTES
    ]

    hoje = agora().date()
    ricardo, mariana, antonio, lucas = medicos[0], *pacientes

    def consulta(pac, med, dh, status="agendada", obs=None):
        execute("INSERT INTO consultas (paciente_id, medico_id, data_hora, status, observacoes) "
                "VALUES (%s, %s, %s, %s, %s)", (pac, med, dh, status, obs))

    # Histórico (dias úteis passados)
    passados = _dias_uteis(hoje, 6, passo=-1)
    consulta(mariana, ricardo, datetime.combine(passados[0], time(9, 0)), "realizada",
             "Pressão 12x8. Retorno em 30 dias com exames.")
    consulta(antonio, ricardo, datetime.combine(passados[0], time(10, 0)), "falta")
    consulta(lucas, medicos[2], datetime.combine(passados[1], time(14, 0)), "realizada",
             "Entorse leve no tornozelo. Repouso.")
    consulta(antonio, medicos[4], datetime.combine(passados[2], time(8, 30)), "realizada")
    consulta(mariana, medicos[1], datetime.combine(passados[3], time(15, 0)), "cancelada")
    consulta(lucas, ricardo, datetime.combine(passados[4], time(11, 0)), "realizada")

    # Hoje (se dia útil): agenda do Dr. Ricardo
    if hoje.weekday() < 5:
        for i, h in enumerate(gerar_horarios(hoje)[2:10:2]):
            consulta([antonio, lucas, mariana, antonio][i], ricardo, h)

    # Futuras
    futuros = _dias_uteis(hoje, 5)
    consulta(mariana, ricardo, datetime.combine(futuros[0], time(9, 0)))
    consulta(mariana, medicos[1], datetime.combine(futuros[2], time(14, 30)))
    consulta(antonio, ricardo, datetime.combine(futuros[0], time(10, 30)))
    consulta(lucas, medicos[3], datetime.combine(futuros[1], time(16, 0)))
    consulta(antonio, medicos[4], datetime.combine(futuros[3], time(8, 0)))
