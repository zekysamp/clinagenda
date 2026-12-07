# Tarefas — ClinAgenda

> Etapa `/speckit-tasks`: plano decomposto em tarefas pequenas e rastreáveis.

| # | Tarefa | Requisitos | Status |
|---|---|---|---|
| T01 | Criar `create_app`, `config.py` e leitura de variáveis de ambiente | RNF10 | ✅ |
| T02 | Criar `schema.sql` com tabelas, *checks* e índices únicos parciais | RNF04, RN03, RN04, RN07 | ✅ |
| T03 | Implementar `db.py` (conexão por requisição, PostgreSQL/SQLite, criação do schema) | RNF04 | ✅ |
| T04 | Implementar `security.py`: CSRF, `login_required`, `role_required` | RNF01–RNF03 | ✅ |
| T05 | Repositórios: usuários, especialidades, médicos, consultas | — | ✅ |
| T06 | Serviço de autenticação: cadastro, validação de CPF, login | RF01, RF02, RN07 | ✅ |
| T07 | Serviço de agendamento: geração de horários, disponibilidade, agendar, cancelar | RF04–RF07, RN01–RN05 | ✅ |
| T08 | Serviço de atendimento: registrar realizada/falta | RF09, RN06, RN08 | ✅ |
| T09 | Serviço administrativo: especialidades, médicos, indicadores | RF10–RF12 | ✅ |
| T10 | Rotas e templates públicos e de autenticação | RF01–RF03 | ✅ |
| T11 | Rotas e templates do paciente | RF04–RF07 | ✅ |
| T12 | Rotas e templates do médico | RF08, RF09 | ✅ |
| T13 | Rotas e templates do admin | RF10–RF12 | ✅ |
| T14 | CSS responsivo e mensagens flash | RNF05 | ✅ |
| T15 | Seed de demonstração | — | ✅ |
| T16 | Testes pytest dos cenários de aceitação | RNF08 | ✅ |
| T17 | `requirements.txt`, `render.yaml`, `/health`, README de deploy | RNF07 | ✅ |
