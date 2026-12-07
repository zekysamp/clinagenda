# Constituição do Projeto — ClinAgenda

> Etapa `/speckit-constitution`: princípios que a IA e a equipe devem respeitar em **todas** as etapas.

## Princípios

1. **A especificação é a fonte da verdade.** Nenhuma funcionalidade é implementada sem um requisito (RF/RNF/RN) correspondente em `02-spec.md`. Nada fora do escopo é adicionado.
2. **Arquitetura em camadas, sem atalhos.** Rotas (apresentação) chamam serviços (regras de negócio), que chamam repositórios (acesso a dados). Rotas nunca executam SQL; repositórios nunca contêm regras de negócio.
3. **Stack fixa.** Python 3.12+, Flask 3 (front-end com templates Jinja2 renderizados no servidor), PostgreSQL 16 via `psycopg` 3, Gunicorn, hospedagem no Render. Sem frameworks de front-end JavaScript.
4. **Integridade garantida no banco.** Regras críticas de agenda (sem conflito de horário, unicidade de CPF/e-mail) são garantidas por *constraints* do PostgreSQL, além da validação no serviço.
5. **Segurança por padrão.** Senhas apenas com hash (Werkzeug/scrypt), token CSRF em todo formulário POST, autorização por perfil em todas as rotas restritas, segredos somente por variáveis de ambiente — nunca no código.
6. **Dados mínimos (LGPD).** Coletar apenas o necessário para o agendamento; CPF exibido mascarado.
7. **Testável.** Cada regra de negócio possui ao menos um teste automatizado (pytest) derivado dos critérios de aceitação.
8. **Simplicidade.** Preferir a solução mais simples que atenda ao requisito; o protótipo é acadêmico, não uma aplicação pronta para produção hospitalar.
