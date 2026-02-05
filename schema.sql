
CREATE TABLE IF NOT EXISTS tb_instituicao (
    id SERIAL PRIMARY KEY,
    codigo TEXT NOT NULL,
    nome TEXT NOT NULL,
    co_uf INTEGER NOT NULL,
    co_municipio INTEGER NOT NULL,
    qt_mat_bas INTEGER NOT NULL,
    qt_mat_prof INTEGER NOT NULL,
    qt_mat_esp INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS tb_usuario (
    id SERIAL PRIMARY KEY,
    nome TEXT NOT NULL,
    cpf TEXT NOT NULL,
    nascimento DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS tb_instituicao_ranking (
    id SERIAL PRIMARY KEY,
    no_entidade TEXT NOT NULL,
    co_entidade TEXT NOT NULL,
    no_uf TEXT,
    sg_uf TEXT,
    co_uf INTEGER,
    no_municipio TEXT,
    co_municipio INTEGER,
    no_mesorregiao TEXT,
    co_mesorregiao TEXT,
    no_microrregiao TEXT,
    co_microrregiao TEXT,
    nu_ano_censo INTEGER NOT NULL,
    no_regiao TEXT,
    co_regiao INTEGER,
    qt_mat_bas INTEGER DEFAULT 0,
    qt_mat_prof INTEGER DEFAULT 0,
    qt_mat_eja INTEGER DEFAULT 0,
    qt_mat_esp INTEGER DEFAULT 0,
    qt_mat_fund INTEGER DEFAULT 0,
    qt_mat_inf INTEGER DEFAULT 0,
    qt_mat_med INTEGER DEFAULT 0,
    qt_mat_zr_na INTEGER DEFAULT 0,
    qt_mat_zr_rur INTEGER DEFAULT 0,
    qt_mat_zr_urb INTEGER DEFAULT 0,
    qt_mat_total INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_ano_total ON tb_instituicao_ranking(nu_ano_censo, qt_mat_total DESC);
CREATE INDEX IF NOT EXISTS idx_co_entidade_ano ON tb_instituicao_ranking(co_entidade, nu_ano_censo);