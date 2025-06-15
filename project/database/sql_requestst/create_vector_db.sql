CREATE EXTENSION vector;

CREATE TABLE modules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), -- ID модуля
    name TEXT NOT NULL UNIQUE,                     -- Системное имя модуля (например, "tilda", "googleSheets")
    label TEXT NOT NULL,                           -- Название понятное для человека(например, "Tilda Form Builder")
    description TEXT,                              -- Описание модуля
    is_public BOOLEAN DEFAULT TRUE,               -- Флаг публичности модуля

    auth_type TEXT CHECK (auth_type IN ('OAUTH2', 'API_KEY', 'BASIC_AUTH')), -- Тип аутентификации
    rest_api_base_url TEXT,                        -- Базовый URL REST API

    categories TEXT[],                             -- Категории модуля (например, ["forms", "crm"])
    embedding vector(1536)                         -- Векторное представление модуля для семантического поиска
);


CREATE TABLE actions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), -- ID действия
    module_id UUID REFERENCES modules(id),         -- Связанный модуль
    name TEXT NOT NULL,                            -- Системное название действия (например, "append_row")
    label TEXT NOT NULL,                           -- Название понятное для человека (например, "Добавить строку в таблицу")
    description TEXT,                              -- Описание действия
    method TEXT NOT NULL,                          -- HTTP метод (например, "POST", "GET")
    endpoint TEXT NOT NULL,                        -- Конечная точка API (например, "/api/v4/sheets/{sheetId}/rows")
    parameters JSONB,                              -- Параметры запроса (например, поля формы)
    embedding VECTOR(1536)                         -- Векторное представление действия для семантического поиска
);

CREATE TABLE triggers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), -- ID триггера
    module_id UUID REFERENCES modules(id),         -- Связанный модуль
    name TEXT NOT NULL,                            -- Системное имя триггера (например, "form_submission")
    label TEXT NOT NULL,                           -- Название понятное для человека (например, "Отправка формы")
    description TEXT,                              -- Описание триггера
    event_type TEXT NOT NULL,                      -- Тип события (например, "webhook", "polling")
    payload_schema JSONB,                          -- Схема данных события
    embedding VECTOR(1536)                         -- Векторное представление триггера для семантического поиска
);

CREATE TABLE connections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), -- ID связи
    trigger_id UUID REFERENCES triggers(id),       -- Связанный триггер
    action_id UUID REFERENCES actions(id),         -- Связанный  действие
    mapping JSONB,                                 -- Маппинг полей между триггером и действием
    created_at TIMESTAMP DEFAULT NOW()             -- Время создания связи
);

