-- Инициализация базы данных для Postgres в Docker
-- Этот файл объединяет все DDL-скрипты из каталога sql_requestst.
-- Он рассчитан на выполнение официальным образом через docker-entrypoint Postgres
-- (смонтировать в /docker-entrypoint-initdb.d/init.sql).

-- 1. Расширение vector и основные таблицы

CREATE EXTENSION IF NOT EXISTS vector;

-- Таблица api_docs_modula
CREATE TABLE IF NOT EXISTS api_docs_modula (
    module_id TEXT PRIMARY KEY,
    link TEXT NOT NULL,
    description TEXT NOT NULL,
    embedding VECTOR(1536)
);

-- Таблица actions
CREATE TABLE IF NOT EXISTS actions (
    id TEXT PRIMARY KEY,
    embedding VECTOR(1536),
    category TEXT,
    description TEXT,
    endpoint_url TEXT,
    label TEXT,
    method_type TEXT,
    name TEXT,
    module_description TEXT,
    module_label TEXT,
    module_name TEXT,
    parentmoduleid TEXT
);

-- Таблица modules
CREATE TABLE IF NOT EXISTS modules (
    id TEXT PRIMARY KEY,
    auth_type TEXT,
    author_id TEXT,
    description TEXT,
    icon_path TEXT,
    is_public TEXT,
    label TEXT,
    name TEXT,
    rest_api_base TEXT,
    theme TEXT,
    webhook_base_url TEXT,
    provider_id TEXT
);

-- Таблица connections
CREATE TABLE IF NOT EXISTS connections (
    id TEXT PRIMARY KEY,
    trigger_id TEXT,
    action_id TEXT,
    mapping TEXT
);

-- Таблица triggers
CREATE TABLE IF NOT EXISTS triggers (
    id TEXT PRIMARY KEY,
    embedding VECTOR(1536),
    category TEXT,
    description TEXT,
    label TEXT,
    name TEXT,
    module_description TEXT,
    module_label TEXT,
    module_name TEXT,
    parentmoduleid TEXT
);

-- Таблица api_docs
CREATE TABLE IF NOT EXISTS api_docs (
    id TEXT PRIMARY KEY,
    module_id TEXT,
    source_url TEXT,
    content TEXT,
    embedding VECTOR(1536),
    chunk_id TEXT
);


-- 2. Вьюхи поверх векторных таблиц

CREATE OR REPLACE VIEW actions_views AS (
  SELECT
    a.id,
    a.embedding,
    a.category,
    a.description,
    a.endpoint_url,
    a.label,
    a.method_type,
    a.name,
    a.module_description,
    a.module_label,
    a.module_name,
    m.rest_api_base,
    m.webhook_base_url,
    m.icon_path,
    m.theme
  FROM actions a
  JOIN modules m
    ON a.module_name::text = m.name::text
);

CREATE OR REPLACE VIEW api_docs_view AS (
  SELECT
    ad.id,
    ad.source_url,
    ad.content,
    ad.embedding,
    ad.chunk_id,
    m.name   AS module_name,
    m.label  AS module_label,
    m.description       AS module_description,
    m.rest_api_base,
    m.webhook_base_url,
    m.id    AS module_id
  FROM api_docs ad
  JOIN modules m
    ON ad.module_id = m.id
);

CREATE OR REPLACE VIEW triggers_view AS (
  SELECT
    t.id,
    t.embedding,
    t.category,
    t.description,
    t.label,
    t.name,
    t.module_description,
    t.module_label,
    t.module_name,
    m.rest_api_base,
    m.webhook_base_url,
    m.icon_path,
    m.theme
  FROM triggers t
  JOIN modules m
    ON t.module_name::text = m.name::text
);

