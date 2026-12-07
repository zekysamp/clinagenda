# Plano Técnico — ClinAgenda

> Etapa `/speckit-plan`: **como** a especificação será construída.

## 1. Arquitetura
Monólito modular em camadas (Flask, renderização no servidor):

```
Navegador ──HTTPS──▶ Gunicorn ▶ Flask
                       routes/       (apresentação: blueprints + templates Jinja2)
                       services/     (regras de negócio RN01–RN08)
                       repositories/ (SQL parametrizado via psycopg 3)
                                        └──▶ PostgreSQL 16 (Render)
```

## 2. Modelo de dados (PostgreSQL)

```sql
usuarios(id SERIAL PK, nome, email UNIQUE, senha_hash, perfil CHECK IN ('paciente','medico','admin'),
         cpf UNIQUE NULL, telefone NULL, criado_em TIMESTAMP)
especialidades(id SERIAL PK, nome UNIQUE)
medicos(id SERIAL PK, usuario_id FK UNIQUE → usuarios, crm UNIQUE, especialidade_id FK → especialidades)
consultas(id SERIAL PK, paciente_id FK → usuarios, medico_id FK → medicos, data_hora TIMESTAMP,
          status CHECK IN ('agendada','realizada','falta','cancelada') DEFAULT 'agendada',
          observacoes TEXT NULL, criado_em, atualizado_em)

-- RN03 e RN04 garantidas no banco (índices únicos parciais):
CREATE UNIQUE INDEX ux_medico_horario   ON consultas(medico_id,  data_hora) WHERE status = 'agendada';
CREATE UNIQUE INDEX ux_paciente_horario ON consultas(paciente_id, data_hora) WHERE status = 'agendada';
```

## 3. Rotas (contrato HTTP)

| Método | Rota | Perfil | Requisito |
|---|---|---|---|
| GET | `/` | público | RF03 |
| GET/POST | `/cadastro` | público | RF01 |
| GET/POST | `/login`, POST `/logout` | público | RF02 |
| GET | `/medicos?especialidade=<id>` | público | RF03 |
| GET | `/agendar/<medico_id>?data=AAAA-MM-DD` | paciente | RF04 |
| POST | `/agendar/<medico_id>` (`data_hora`) | paciente | RF05 |
| GET | `/minhas-consultas` | paciente | RF06 |
| POST | `/consultas/<id>/cancelar` | paciente | RF07 |
| GET | `/medico/agenda?data=` | médico | RF08 |
| POST | `/medico/consultas/<id>/atendimento` | médico | RF09 |
| GET | `/admin` | admin | RF12 |
| GET/POST | `/admin/especialidades` | admin | RF10 |
| GET/POST | `/admin/medicos` | admin | RF11 |
| GET | `/admin/consultas?data=&status=` | admin | RF12 |
| GET | `/health` | público | RNF07 |

## 4. Estrutura de pastas
```
clinagenda/
├── app.py                  # ponto de entrada (gunicorn app:app)
├── clinica/
│   ├── __init__.py         # create_app(), registro de blueprints
│   ├── config.py           # variáveis de ambiente
│   ├── db.py               # conexão, execução de SQL, criação do schema
│   ├── schema.sql          # DDL PostgreSQL
│   ├── security.py         # CSRF, login_required, role_required
│   ├── seed.py             # dados de demonstração
│   ├── repositories/       # usuarios, especialidades, medicos, consultas
│   ├── services/           # auth, agendamento, atendimento, admin
│   ├── routes/             # publico, auth, paciente, medico, admin
│   ├── templates/          # Jinja2
│   └── static/style.css
├── tests/                  # pytest (critérios de aceitação)
├── specs/                  # constitution, spec, plan, tasks, prompts
├── requirements.txt
└── render.yaml             # Blueprint do Render (web + PostgreSQL)
```

## 5. Decisões técnicas relevantes
- Horários e "agora" calculados no fuso `America/Sao_Paulo` (o servidor do Render roda em UTC).
- O schema é criado automaticamente na inicialização (`CREATE TABLE IF NOT EXISTS`), dispensando shell no plano gratuito do Render; com `SEED_DEMO=1` dados de demonstração são inseridos se o banco estiver vazio.
- Para desenvolvimento local sem PostgreSQL, `db.py` aceita SQLite como alternativa (mesmo SQL, placeholders convertidos). **Produção usa sempre PostgreSQL.**
- Conflito de horário: o serviço verifica antes, e a violação do índice único (corrida entre dois pacientes) é convertida em "Horário indisponível".

## 6. Testes
pytest com cliente de teste do Flask, cobrindo os cenários da seção 6 da especificação.
