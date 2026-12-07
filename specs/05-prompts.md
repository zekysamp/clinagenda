# Prompts utilizados (registro do processo com IA)

Ferramenta: **Claude (Anthropic)**, modelo Claude Opus 5.5, em modo agente (lê arquivos, escreve código e executa testes).
Os arquivos `01-constitution.md`, `02-spec.md`, `03-plan.md` e `04-tasks.md` foram anexados como contexto em todos os prompts.

---

## Prompt 1 — Implementação guiada pela especificação

```
Contexto: ClinAgenda, aplicação web de agendamento de consultas para clínicas
pequenas. Arquitetura monolítica modular em camadas (routes → services →
repositories → PostgreSQL), conforme 03-plan.md.

Tecnologias: Python 3.12+, Flask 3 com templates Jinja2 (front-end renderizado
no servidor), PostgreSQL 16 via psycopg 3 (SQL parametrizado, sem ORM),
Gunicorn, deploy no Render.

Funcionalidades: implemente RF01 a RF12 exatamente como descritos em 02-spec.md,
seguindo a ordem das tarefas T01–T17 de 04-tasks.md.

Regras de negócio: RN01 a RN08. RN03 e RN04 devem ser garantidas TAMBÉM no
banco, com índices únicos parciais (WHERE status = 'agendada').

Restrições:
- Respeite a constituição (01-constitution.md).
- Rotas não executam SQL; repositórios não contêm regra de negócio.
- Senhas com hash do Werkzeug; CSRF em todo POST; SECRET_KEY e DATABASE_URL
  apenas por variável de ambiente.
- Horários no fuso America/Sao_Paulo.
- Não adicione funcionalidades da seção "Fora do escopo".
- Schema criado automaticamente na inicialização (Render gratuito não tem shell).

Critérios de aceitação: todos os cenários da seção 6 de 02-spec.md.

Resultado esperado: código completo, templates responsivos em português,
requirements.txt, render.yaml e testes pytest que cubram cada cenário.

Antes de implementar: apresente o plano de arquivos e as dúvidas.
```

**Resposta da IA (resumo do plano apresentado):** 44 arquivos organizados em 4 camadas; dúvida levantada sobre testar sem PostgreSQL local → decisão registrada no plano (SQLite apenas para testes/desenvolvimento, PostgreSQL em produção; schema validado no PostgreSQL 16 real).

---

## Prompt 2 — Testes baseados na especificação

```
Gere testes pytest para cada cenário "Dado/Quando/Então" da seção 6 de
02-spec.md. Cada teste deve citar no nome o cenário que valida (ex.:
test_2_4_conflito_de_horario). Use um banco temporário por teste.
Não altere o código de produção para fazer um teste passar sem antes
apontar qual requisito estaria sendo violado.
```

---

## Prompt 3 — Correção delimitada (ciclo de validação real)

Na primeira execução, 24 de 26 testes passaram. Falharam `test_3_3_cancelar_com_menos_de_2h` e `test_4_1_agenda_do_dia`.

```
Os testes test_3_3 e test_4_1 falharam. Compare o comportamento com os
cenários 3.3 e 4.1 da especificação e identifique se o erro está no código
de produção ou no teste. Corrija apenas o lado errado e reexecute.
```

**Diagnóstico da IA:** o código de produção estava correto. Os testes inseriam consultas com `paciente_id = 5` (Lucas), mas faziam login como Mariana (`id = 4`); por isso a aplicação respondeu 404 ("consulta de outro paciente"), exatamente como exige o Cenário 3.4. Apenas os testes foram corrigidos → **26/26 aprovados**. O código de produção não foi alterado (princípio 1 da constituição).

---

## Prompt 4 — Validação no PostgreSQL

```
Os testes rodam em SQLite. Prove que o mesmo SQL funciona no PostgreSQL 16:
capture todas as instruções executadas pela suíte de testes e reexecute-as
em um PostgreSQL 16 limpo, comparando sucesso/erro instrução a instrução.
Demonstre também o índice único parcial ux_medico_horario.
```

**Resultado:** 26 testes, **524 instruções SQL reexecutadas no PostgreSQL 16.15, 524 com o mesmo resultado, 0 divergências** (incluindo as violações de *constraint* esperadas).

---

## Prompt 5 — Preparação para publicação

```
Prepare o projeto para o Render conforme RNF07 e RNF10: render.yaml com um
Web Service Python (build: pip install -r requirements.txt; start:
gunicorn app:app) e um banco PostgreSQL gratuito, ligando DATABASE_URL
automaticamente e gerando SECRET_KEY. Adicione /health. Escreva no README o
passo a passo de deploy.
```
