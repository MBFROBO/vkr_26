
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
