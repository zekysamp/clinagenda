-- ClinAgenda — schema PostgreSQL 16
-- Criado automaticamente na inicialização (CREATE ... IF NOT EXISTS).

CREATE TABLE IF NOT EXISTS usuarios (
    id          SERIAL PRIMARY KEY,
    nome        VARCHAR(120) NOT NULL,
    email       VARCHAR(160) NOT NULL UNIQUE,
    senha_hash  VARCHAR(255) NOT NULL,
    perfil      VARCHAR(10)  NOT NULL CHECK (perfil IN ('paciente', 'medico', 'admin')),
    cpf         VARCHAR(11)  UNIQUE,
    telefone    VARCHAR(20),
    criado_em   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS especialidades (
    id    SERIAL PRIMARY KEY,
    nome  VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS medicos (
    id                SERIAL PRIMARY KEY,
    usuario_id        INTEGER NOT NULL UNIQUE REFERENCES usuarios(id) ON DELETE CASCADE,
    crm               VARCHAR(20) NOT NULL UNIQUE,
    especialidade_id  INTEGER NOT NULL REFERENCES especialidades(id)
);

CREATE TABLE IF NOT EXISTS consultas (
    id            SERIAL PRIMARY KEY,
    paciente_id   INTEGER   NOT NULL REFERENCES usuarios(id),
    medico_id     INTEGER   NOT NULL REFERENCES medicos(id),
    data_hora     TIMESTAMP NOT NULL,
    status        VARCHAR(10) NOT NULL DEFAULT 'agendada'
                  CHECK (status IN ('agendada', 'realizada', 'falta', 'cancelada')),
    observacoes   TEXT,
    criado_em     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- RN03: um médico não pode ter duas consultas ativas no mesmo horário
CREATE UNIQUE INDEX IF NOT EXISTS ux_medico_horario
    ON consultas (medico_id, data_hora) WHERE status = 'agendada';

-- RN04: um paciente não pode ter duas consultas ativas no mesmo horário
CREATE UNIQUE INDEX IF NOT EXISTS ux_paciente_horario
    ON consultas (paciente_id, data_hora) WHERE status = 'agendada';

CREATE INDEX IF NOT EXISTS ix_consultas_data ON consultas (data_hora);
