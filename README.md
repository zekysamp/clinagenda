# ClinAgenda — Agendamento de Consultas

Protótipo da AV2 de Arquitetura de Software. **Aplicação online:** https://clinagenda-ebwq.onrender.com Python 3.12 + Flask 3 (templates Jinja2) + PostgreSQL 16, publicado no Render.
A documentação de arquitetura e as especificações (Spec-Driven Development) estão em [`specs/`](specs/).

## Rodar localmente

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Opção A — com PostgreSQL local
export DATABASE_URL=postgresql://usuario:senha@localhost:5432/clinagenda
# Opção B — sem PostgreSQL (somente desenvolvimento): não defina DATABASE_URL; usa SQLite

python app.py          # http://localhost:5000
pytest -q              # 26 testes dos critérios de aceitação
```

O schema é criado automaticamente e, com `SEED_DEMO=1` (padrão), dados de demonstração são inseridos quando o banco está vazio.

| Perfil | E-mail | Senha |
|---|---|---|
| Paciente | mariana@email.com | paciente123 |
| Médico | ricardo@clinagenda.com | medico123 |
| Admin | admin@clinagenda.com | admin123 |

## Publicar no Render (≈ 10 minutos)

1. Crie um repositório no GitHub e envie esta pasta:
   ```bash
   git init && git add . && git commit -m "ClinAgenda"
   git branch -M main
   git remote add origin https://github.com/SEU_USUARIO/clinagenda.git
   git push -u origin main
   ```
2. Em <https://dashboard.render.com> → **New +** → **Blueprint** → conecte o repositório.
3. O Render lê o `render.yaml` e cria **dois recursos**: o banco `clinagenda-db` (PostgreSQL, gratuito) e o Web Service `clinagenda`. Clique em **Apply**.
4. Aguarde o build (`pip install -r requirements.txt`) e o start (`gunicorn app:app`). Quando aparecer **Live**, abra a URL `https://clinagenda-XXXX.onrender.com`.
5. Teste `/health` (deve responder `{"status": "ok"}`) e faça login com as contas acima.

**Sem Blueprint (manual):** crie primeiro **New → PostgreSQL** (plano Free), copie a *Internal Database URL*; depois **New → Web Service** → repositório → Runtime *Python 3* → Build `pip install -r requirements.txt` → Start `gunicorn app:app --workers 2 --preload --bind 0.0.0.0:$PORT` → em *Environment* adicione `DATABASE_URL` (a URL copiada), `SECRET_KEY` (qualquer texto longo e aleatório) e `PYTHON_VERSION=3.12.7`.

**Observações do plano gratuito:** o serviço "dorme" após 15 min sem acesso (a primeira abertura leva ~50 s) e o banco PostgreSQL gratuito expira 30 dias após a criação — publique perto da data de entrega ou recrie o banco.

## Estrutura

```
app.py                 ponto de entrada (gunicorn app:app)
clinica/
  routes/              apresentação (blueprints Flask)
  services/            regras de negócio RN01–RN08
  repositories/        SQL parametrizado
  db.py · schema.sql   acesso ao PostgreSQL e DDL
  security.py          CSRF, login e perfis
  templates/ static/   front-end (Jinja2 + CSS responsivo)
tests/                 pytest — um teste por cenário da especificação
specs/                 constitution · spec · plan · tasks · prompts
render.yaml            infraestrutura como código (Render)
```
