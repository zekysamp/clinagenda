# Especificação Funcional — ClinAgenda

> Etapa `/speckit-specify`: **o que** o sistema deve fazer e **como validar**. Sem decisões de implementação.

## 1. Contexto

Clínicas médicas de pequeno porte ainda agendam consultas por telefone e WhatsApp, anotando em planilhas ou agendas de papel. Isso gera horários duplicados, faltas sem registro, filas no telefone e nenhuma visão gerencial. O **ClinAgenda** é uma aplicação web em que o paciente agenda sua consulta sozinho, o médico acompanha a própria agenda e a administração da clínica tem controle e indicadores.

## 2. Atores

| Ator | Descrição |
|---|---|
| Paciente | Pessoa que se cadastra e agenda, consulta e cancela suas consultas. |
| Médico | Profissional que visualiza a agenda e registra o atendimento. |
| Administrador (recepção) | Funcionário que cadastra especialidades e médicos e acompanha indicadores. |

## 3. Requisitos funcionais

| ID | Requisito | Ator | Prioridade |
|---|---|---|---|
| RF01 | Permitir o cadastro de paciente com nome, e-mail, CPF, telefone e senha. | Paciente | Alta |
| RF02 | Autenticar usuários (login/logout) e direcioná-los à área do seu perfil. | Todos | Alta |
| RF03 | Listar especialidades e os médicos de cada especialidade. | Público | Alta |
| RF04 | Exibir os horários livres de um médico em uma data escolhida. | Paciente | Alta |
| RF05 | Agendar consulta em um horário livre. | Paciente | Alta |
| RF06 | Listar as consultas do paciente (próximas e histórico). | Paciente | Alta |
| RF07 | Cancelar consulta agendada. | Paciente | Alta |
| RF08 | Exibir a agenda do médico por data. | Médico | Alta |
| RF09 | Registrar o atendimento (realizada ou falta) com observações. | Médico | Média |
| RF10 | Cadastrar e listar especialidades. | Admin | Média |
| RF11 | Cadastrar médicos (usuário, CRM e especialidade). | Admin | Média |
| RF12 | Painel com indicadores e lista geral de consultas com filtros. | Admin | Média |

## 4. Regras de negócio

| ID | Regra |
|---|---|
| RN01 | Consultas duram 30 min. Horários: segunda a sexta, 08:00–12:00 e 13:00–18:00 (último início 17:30). |
| RN02 | Não é possível agendar no passado nem com mais de 60 dias de antecedência. |
| RN03 | Um médico não pode ter duas consultas **ativas** (status `agendada`) no mesmo horário. |
| RN04 | Um paciente não pode ter duas consultas ativas no mesmo horário. |
| RN05 | O paciente pode cancelar apenas as próprias consultas, e somente até 2 horas antes do horário. |
| RN06 | Somente o médico responsável registra o atendimento, e apenas a partir do horário da consulta. |
| RN07 | E-mail e CPF são únicos; CPF deve ter 11 dígitos válidos (dígitos verificadores). |
| RN08 | Ciclo de vida da consulta: `agendada` → `realizada` \| `falta` \| `cancelada`. Estados finais não mudam. |

## 5. Requisitos não funcionais

| ID | Categoria | Requisito |
|---|---|---|
| RNF01 | Segurança | Senhas armazenadas apenas como hash; sessão assinada com `SECRET_KEY` vinda de variável de ambiente. |
| RNF02 | Segurança | Controle de acesso por perfil em todas as rotas restritas (paciente, médico, admin). |
| RNF03 | Segurança | Proteção CSRF em todos os formulários POST. |
| RNF04 | Confiabilidade | Dados persistidos em PostgreSQL; integridade garantida por *constraints* (índice único parcial). |
| RNF05 | Usabilidade | Interface responsiva (celular e desktop), em português, com mensagens claras de sucesso e erro. |
| RNF06 | Desempenho | Páginas principais respondem em menos de 2 s no plano gratuito do Render. |
| RNF07 | Disponibilidade | Aplicação publicada no Render com endpoint `/health` para verificação. |
| RNF08 | Manutenibilidade | Código em camadas (rotas, serviços, repositórios) e testes automatizados com pytest. |
| RNF09 | Privacidade (LGPD) | Coleta mínima de dados; CPF mascarado nas telas (`***.456.789-**`). |
| RNF10 | Portabilidade | Configuração por variáveis de ambiente (`DATABASE_URL`, `SECRET_KEY`), padrão 12-factor. |

## 6. Funcionalidades e critérios de aceitação (Dado / Quando / Então)

### F1 — Cadastro e login (RF01, RF02, RN07)
- **Cenário 1.1 — cadastro válido.** *Dado* um visitante com CPF válido e e-mail não usado, *quando* envia o formulário, *então* a conta de paciente é criada e ele é levado ao login com mensagem de sucesso.
- **Cenário 1.2 — e-mail ou CPF repetido.** *Dado* um e-mail já cadastrado, *quando* tenta se cadastrar, *então* vê "E-mail ou CPF já cadastrado" e nada é gravado.
- **Cenário 1.3 — CPF inválido.** *Quando* informa CPF com dígitos verificadores errados, *então* vê "CPF inválido".
- **Cenário 1.4 — login.** *Dado* credenciais corretas, *quando* faz login, *então* é levado a: paciente → "Minhas consultas", médico → "Minha agenda", admin → "Painel".
- **Cenário 1.5 — senha errada.** *Então* vê "E-mail ou senha inválidos" (sem dizer qual dos dois está errado).

### F2 — Agendamento (RF03, RF04, RF05, RN01–RN04)
- **Cenário 2.1 — horários livres.** *Dado* um médico com consulta às 09:00 em uma data, *quando* o paciente consulta essa data, *então* 09:00 não aparece e os demais horários de RN01 aparecem.
- **Cenário 2.2 — fim de semana.** *Quando* a data é sábado ou domingo, *então* nenhum horário é exibido e aparece "A clínica não atende nesta data".
- **Cenário 2.3 — agendamento com sucesso.** *Dado* um horário livre, *quando* o paciente confirma, *então* a consulta é criada com status `agendada` e aparece em "Minhas consultas".
- **Cenário 2.4 — conflito.** *Dado* que outro paciente ocupou o horário instantes antes, *quando* o paciente confirma, *então* vê "Horário indisponível" e nenhuma consulta duplicada existe (garantido pelo banco).
- **Cenário 2.5 — passado / fora da janela.** *Quando* tenta agendar no passado ou além de 60 dias, *então* a operação é recusada.
- **Cenário 2.6 — não autenticado.** *Quando* um visitante tenta agendar, *então* é levado ao login.

### F3 — Minhas consultas e cancelamento (RF06, RF07, RN05)
- **Cenário 3.1** — paciente vê apenas as próprias consultas, separadas em "Próximas" e "Histórico".
- **Cenário 3.2** — cancelar com mais de 2 h de antecedência muda o status para `cancelada` e libera o horário.
- **Cenário 3.3** — cancelar com menos de 2 h é recusado com mensagem.
- **Cenário 3.4** — tentar cancelar consulta de outro paciente retorna 404.

### F4 — Agenda do médico (RF08, RF09, RN06, RN08)
- **Cenário 4.1** — o médico vê suas consultas da data selecionada, ordenadas por horário, com nome do paciente.
- **Cenário 4.2** — após o horário, o médico marca "Realizada" ou "Falta" e pode registrar observações.
- **Cenário 4.3** — registrar atendimento antes do horário, ou de consulta de outro médico, é recusado.

### F5 — Administração (RF10, RF11, RF12)
- **Cenário 5.1** — admin cadastra especialidade; nome repetido é recusado.
- **Cenário 5.2** — admin cadastra médico com nome, e-mail, senha inicial, CRM e especialidade; ele passa a aparecer na lista pública.
- **Cenário 5.3** — painel mostra: consultas de hoje, agendadas futuras, canceladas no mês e taxa de faltas.
- **Cenário 5.4** — paciente ou médico que acessa `/admin` recebe 403.

## 7. Fora do escopo (versão do protótipo)
Pagamentos e convênios; prontuário eletrônico completo; teleconsulta; notificações por e-mail/SMS/WhatsApp; recuperação de senha; aplicativo mobile nativo; bloqueio de agenda por férias do médico.
