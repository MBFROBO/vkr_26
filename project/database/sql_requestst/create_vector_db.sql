-- Включаем расширение pgvector для работы с векторами
CREATE EXTENSION IF NOT EXISTS vector;

-- Таблица: modules
-- Хранит информацию о модулях (интеграциях)
CREATE TABLE modules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL UNIQUE,
    label TEXT NOT NULL,
    description TEXT,
    is_public BOOLEAN DEFAULT TRUE,
    auth_type TEXT CHECK (auth_type IN ('OAUTH2', 'API_KEY', 'BASIC_AUTH')),
    rest_api_base_url TEXT,
    categories TEXT[],
    embedding vector(1536)  -- Векторное представление модуля

    -- Индекс на embedding для семантического поиска
    
);

create INDEX ON modules USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);

-- Таблица: actions
-- Действия, которые можно выполнить в рамках модуля
CREATE TABLE actions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    module_id UUID NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    label TEXT NOT NULL,
    description TEXT,
    method TEXT NOT NULL CHECK (method IN ('GET', 'POST', 'PUT', 'PATCH', 'DELETE')),
    endpoint TEXT NOT NULL,
    parameters JSONB,
    embedding vector(1536)

    -- Уникальность внутри модуля по имени действия?
    -- Можно добавить, если нужно: CONSTRAINT unique_module_action UNIQUE (module_id, name)

    -- Индексы
    
);

create INDEX ON actions (module_id);
create INDEX ON actions USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);

-- Таблица: triggers
-- События, которые могут запускать автоматизации
CREATE TABLE triggers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    module_id UUID NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    label TEXT NOT NULL,
    description TEXT,
    event_type TEXT NOT NULL CHECK (event_type IN ('webhook', 'polling')),
    payload_schema JSONB,
    embedding vector(1536)

    -- Уникальность внутри модуля по имени триггера?
    -- CONSTRAINT unique_module_trigger UNIQUE (module_id, name)

    -- Индексы

);

create INDEX ON triggers (module_id);
create INDEX ON triggers USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);

-- Таблица: connections
-- Связи между триггерами и действиями (логика автоматизации)
CREATE TABLE connections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trigger_id UUID NOT NULL REFERENCES triggers(id) ON DELETE CASCADE,
    action_id UUID NOT NULL REFERENCES actions(id) ON DELETE CASCADE,
    mapping JSONB,  -- Соответствие полей: например, {"email": "{{trigger.payload.email}}"}
    created_at TIMESTAMP DEFAULT NOW()

);

create INDEX ON connections (trigger_id);
create INDEX ON connections (action_id);
create INDEX ON connections (created_at);

-- Таблица: api_docs_modula
-- Документация по API для модулей (например, ссылка на официальную документацию)
CREATE TABLE api_docs_modula (
    module_id UUID PRIMARY KEY REFERENCES modules(id) ON DELETE CASCADE,
    link TEXT NOT NULL,
    description TEXT NOT NULL,
    embedding vector(1536)

    -- Индекс для векторного поиска по документации
    
);

create INDEX ON api_docs_modula USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);