# Архитектурная переработка системы

## Текущая архитектура

Текущая система использует следующие компоненты:
- **FastAPI** - веб-фреймворк для API
- **Celery** - для асинхронных задач
- **Redis** - как брокер сообщений и хранилище результатов
- **SQLAlchemy** - ORM для работы с БД
- **Временные сессии** - хранятся в памяти
- **Векторные эмбеддинги** - для поиска и рекомендаций

## Цели переработки

1. **Центральная роль СУБД**: все данные (сессии, логи, промпты, конфиги) должны храниться в базе данных
2. **Интеграция с Apache Airflow**: замена Celery на Airflow для управления задачами
3. **Мониторинг**: интеграция с Grafana и Elastic/Kibana
4. **Сохранение текущей функциональности**: все существующие возможности должны остаться

## Новая архитектура

### 1. Управление задачами через Airflow

#### Текущая структура Celery задач:
- `create_task` - создание новой сессии
- `start_chat` - начало чата
- `generate_followup_questions` - генерация наводящих вопросов
- `add_context` - добавление контекста
- `generate_answer` - генерация ответа
- `generate_result` - генерация результата
- `get_context` - получение контекста
- `demo` - демонстрационный ответ

#### Перевод задач в Airflow:
- Использование Airflow DAGs для каждой цепочки задач
- Хранение состояния задач в БД
- Использование Airflow API для запуска задач

### 2. Хранение данных в БД

#### Новые таблицы для сессий:
```sql
CREATE TABLE sessions (
    session_id UUID PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'active',
    user_data JSONB
);

CREATE TABLE session_messages (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES sessions(session_id),
    role VARCHAR(20), -- 'user', 'assistant'
    content TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);
```

#### Таблицы для логирования:
```sql
CREATE TABLE logs (
    id SERIAL PRIMARY KEY,
    level VARCHAR(20),
    message TEXT,
    module VARCHAR(100),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_id UUID,
    task_id VARCHAR(100),
    metadata JSONB
);
```

#### Таблицы для конфигураций:
```sql
CREATE TABLE system_configs (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE prompts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    content TEXT,
    type VARCHAR(50), -- 'system', 'user', 'assistant'
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 3. Интеграция с Airflow

#### Установка и конфигурация:
- Docker-контейнер с Airflow
- Airflow API для программного управления DAGs
- Интеграция с FastAPI через HTTP-запросы

#### Пример DAG для сессии чата:
```python
from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from datetime import datetime, timedelta

def create_session(**context):
    # Логика создания сессии
    pass

def start_chat(**context):
    # Логика начала чата
    pass

dag = DAG(
    'chat_session_dag',
    default_args={
        'owner': 'data_team',
        'retries': 1,
        'retry_delay': timedelta(minutes=5),
    },
    description='DAG для управления сессией чата',
    schedule_interval=None,
    start_date=datetime(2023, 1, 1),
    catchup=False,
)

create_session_task = PythonOperator(
    task_id='create_session',
    python_callable=create_session,
    dag=dag,
)

start_chat_task = PythonOperator(
    task_id='start_chat',
    python_callable=start_chat,
    dag=dag,
)

create_session_task >> start_chat_task
```

### 4. Мониторинг с Grafana и Elastic

#### ELK Stack:
- **Elasticsearch** - хранение логов
- **Logstash** - сбор и парсинг логов
- **Kibana** - визуализация логов

#### Интеграция:
- Настройка логирования в Elasticsearch
- Создание индексов для различных типов данных
- Настройка Kibana dashboards

#### Grafana:
- Подключение к PostgreSQL для метрик
- Визуализация производительности системы
- Мониторинг состояния задач в Airflow

## Реализация изменений

### Этап 1: Подготовка базы данных

1. Создание новых таблиц для сессий, логов и конфигов
2. Миграция существующих данных
3. Обновление CRUD-операций

### Этап 2: Интеграция с Airflow

1. Установка Airflow в docker-compose
2. Создание DAGs для основных процессов
3. Интеграция с FastAPI через API-вызовы

### Этап 3: Обновление бизнес-логики

1. Переписывание сессий для работы с БД
2. Обновление логики обработки задач
3. Адаптация существующих функций под новую архитектуру

### Этап 4: Настройка мониторинга

1. Настройка ELK stack
2. Интеграция с Grafana
3. Создание дашбордов

## Сохранение текущей логики

### API-совместимость
- Все существующие endpoint'ы остаются без изменений
- Внутренняя реализация меняется на работу с Airflow и БД

### Функциональность
- Все текущие возможности системы сохраняются
- Улучшается масштабируемость и надежность

## Пример нового workflow

### Создание сессии через Airflow:
1. FastAPI получает запрос на создание сессии
2. Вызывает Airflow API для запуска DAG
3. DAG создает запись в таблице sessions
4. Возвращает session_id обратно в API

### Обработка сообщений:
1. Сообщения сохраняются в session_messages
2. Запускается DAG для обработки
3. Результат сохраняется в БД
4. Возвращается через API

## Преимущества новой архитектуры

1. **Централизованное хранение данных** - вся информация в БД
2. **Надежность** - Airflow обеспечивает надежное выполнение задач
3. **Мониторинг** - полная видимость работы системы
4. **Масштабируемость** - легче масштабировать по сравнению с Celery
5. **Управляемость** - удобный интерфейс для управления задачами

## Заключение

Эта архитектурная переработка позволит создать более надежную, масштабируемую и управляемую систему, при этом сохранив всю текущую функциональность. Переход будет поэтапным, чтобы минимизировать риски и обеспечить непрерывность работы.