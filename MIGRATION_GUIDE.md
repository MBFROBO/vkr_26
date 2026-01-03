# Руководство по миграции на новую архитектуру

## Обзор изменений

В этом руководстве описаны шаги для миграции текущей системы с использованием Celery на новую архитектуру с Apache Airflow, централизованным хранением данных в БД и интеграцией с системами мониторинга.

## 1. Подготовка базы данных

### 1.1 Создание новых таблиц

Необходимо создать новые таблицы в базе данных для хранения:
- Сессий пользователей
- Сообщений в сессиях
- Логов приложения
- Системных конфигураций
- Шаблонов промптов

```sql
-- Таблица сессий
CREATE TABLE sessions (
    session_id UUID PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'active',
    user_data JSONB
);

-- Таблица сообщений сессии
CREATE TABLE session_messages (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES sessions(session_id),
    role VARCHAR(20), -- 'user', 'assistant', 'system'
    content TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Таблица логов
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

-- Таблица системных конфигураций
CREATE TABLE system_configs (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица шаблонов промптов
CREATE TABLE prompts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    content TEXT,
    type VARCHAR(50), -- 'system', 'user', 'assistant'
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 1.2 Миграция существующих данных

Если в системе уже есть данные, необходимо создать скрипты миграции для переноса:
- Сессий из памяти в БД
- Сообщений пользователей
- Конфигураций

## 2. Замена Celery на Airflow

### 2.1 Обновление worker.py

Текущий файл `project/worker.py` должен быть заменен или дополнен адаптером для Airflow. Пример реализации находится в файле `airflow_worker_adapter.py`.

### 2.2 Создание DAGs

Для каждой текущей Celery-задачи необходимо создать соответствующий DAG в Airflow:

- `create_task` → DAG для создания сессии
- `start_chat` → DAG для начала чата
- `generate_followup_questions` → DAG для генерации вопросов
- `add_context` → DAG для добавления контекста
- `generate_answer` → DAG для генерации ответа
- `generate_result` → DAG для генерации результата
- `demo` → DAG для демонстрационного ответа

### 2.3 Обновление API endpoints

Файлы `project/main.py` и `project/worker.py` требуют обновления для использования Airflow API вместо Celery:

```python
# Вместо:
task_id = create_task.delay().id

# Использовать:
task_result = airflow_worker.create_task()
task_id = task_result["id"]
```

## 3. Интеграция с системами мониторинга

### 3.1 Логирование в Elasticsearch

Настройка логирования приложения в Elasticsearch для последующей визуализации в Kibana:

```python
import logging
from pythonjsonlogger import jsonlogger
from datetime import datetime
import requests
import json

class ElasticsearchHandler(logging.Handler):
    def __init__(self, es_url, index_name):
        super().__init__()
        self.es_url = es_url
        self.index_name = index_name

    def emit(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Добавляем в Elasticsearch
        requests.post(
            f"{self.es_url}/{self.index_name}/_doc",
            json=log_entry,
            headers={"Content-Type": "application/json"}
        )
```

### 3.2 Метрики в Grafana

Настройка экспорта метрик приложения в формате, поддерживаемом Grafana (Prometheus, InfluxDB и т.д.)

## 4. Обновление конфигурации приложения

### 4.1 Переменные окружения

Обновите файл `.env` или соответствующую конфигурацию:

```bash
# База данных
DATABASE_URL=postgresql+psycopg2://user:password@localhost/dbname

# Airflow
AIRFLOW_BASE_URL=http://localhost:8080
AIRFLOW_USERNAME=admin
AIRFLOW_PASSWORD=admin

# Elasticsearch
ELASTICSEARCH_URL=http://localhost:9200

# Redis (временно, до полного перехода)
REDIS_URL=redis://localhost:6379/0
```

### 4.2 Обновление docker-compose

Используйте файл `docker-compose-airflow.yml` вместо текущего `docker-compose.yaml`.

## 5. Постепенная миграция

### 5.1 Этап 1: Подготовка инфраструктуры

1. Запустите новую инфраструктуру с Airflow и ELK stack
2. Создайте таблицы в базе данных
3. Проверьте подключение к Airflow API

### 5.2 Этап 2: Адаптация worker'ов

1. Замените Celery-задачи на вызовы Airflow API
2. Проверьте работоспособность основных функций
3. Обеспечьте совместимость с существующим API

### 5.3 Этап 3: Миграция сессий

1. Перенесите сессии из памяти в базу данных
2. Обновите логику работы с сессиями
3. Проверьте сохранение и восстановление контекста

### 5.4 Этап 4: Интеграция мониторинга

1. Настройте логирование в Elasticsearch
2. Создайте дашборды в Kibana
3. Настройте мониторинг в Grafana

## 6. Тестирование

После каждой фазы миграции необходимо проводить комплексное тестирование:

1. Unit-тесты для новых компонентов
2. Интеграционные тесты для проверки взаимодействия компонентов
3. Тестирование производительности
4. Тестирование надежности (обработка ошибок, восстановление после сбоев)

## 7. Обратная совместимость

Для обеспечения плавного перехода рекомендуется:

1. Поддерживать старые API endpoint'ы до полной миграции
2. Использовать feature flags для постепенного включения новых функций
3. Обеспечить возможность отката к старой версии при необходимости

## 8. Дополнительные соображения

### 8.1 Безопасность

- Проверьте настройки аутентификации для Airflow
- Обеспечьте безопасный доступ к API
- Защитите конфиденциальные данные в логах

### 8.2 Производительность

- Оптимизируйте запросы к базе данных
- Настройте кэширование при необходимости
- Мониторьте производительность новых компонентов

### 8.3 Масштабируемость

- Проверьте поведение системы под нагрузкой
- Настройте горизонтальное масштабирование при необходимости
- Обеспечьте отказоустойчивость компонентов

## Заключение

Эта миграция значительно улучшит архитектуру системы, обеспечив централизованное хранение данных, надежное управление задачами через Airflow и полную видимость работы системы через интеграцию с Grafana и ELK stack. Переход должен быть пошаговым и тщательно протестированным, чтобы минимизировать риски и обеспечить непрерывность работы.