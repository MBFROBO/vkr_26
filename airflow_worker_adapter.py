"""
Адаптер для работы с Airflow API вместо Celery
"""
import os
import requests
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
import json


class AirflowAPIAdapter:
    """
    Класс-адаптер для взаимодействия с Airflow API
    """
    
    def __init__(self, airflow_base_url: str = None):
        self.airflow_base_url = airflow_base_url or os.getenv(
            "AIRFLOW_BASE_URL", "http://localhost:8080"
        )
        self.username = os.getenv("AIRFLOW_USERNAME", "admin")
        self.password = os.getenv("AIRFLOW_PASSWORD", "admin")
        
        # Создаем сессию с аутентификацией
        self.session = requests.Session()
        self.session.auth = (self.username, self.password)
        self.session.headers.update({"Content-Type": "application/json"})
    
    def trigger_dag(self, dag_id: str, conf: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Запуск DAG через Airflow API
        """
        url = f"{self.airflow_base_url}/api/v1/dags/{dag_id}/dagRuns"
        
        payload = {
            "dag_run_id": f"manual__{datetime.now().isoformat()}",
            "conf": conf or {}
        }
        
        response = self.session.post(url, json=payload)
        
        if response.status_code == 200:
            return response.json()
        else:
            response.raise_for_status()
    
    def get_dag_run_status(self, dag_id: str, dag_run_id: str) -> Dict[str, Any]:
        """
        Получение статуса выполнения DAG Run
        """
        url = f"{self.airflow_base_url}/api/v1/dags/{dag_id}/dagRuns/{dag_run_id}"
        response = self.session.get(url)
        
        if response.status_code == 200:
            return response.json()
        else:
            response.raise_for_status()
    
    def get_task_instance(self, dag_id: str, dag_run_id: str, task_id: str) -> Dict[str, Any]:
        """
        Получение информации о конкретной задаче в DAG Run
        """
        url = f"{self.airflow_base_url}/api/v1/dags/{dag_id}/dagRuns/{dag_run_id}/taskInstances/{task_id}"
        response = self.session.get(url)
        
        if response.status_code == 200:
            return response.json()
        else:
            response.raise_for_status()


class AirflowWorker:
    """
    Worker для выполнения задач через Airflow вместо Celery
    """
    
    def __init__(self):
        self.airflow_adapter = AirflowAPIAdapter()
    
    def create_task(self) -> Dict[str, Any]:
        """
        Создание новой сессии через Airflow
        """
        dag_id = "chat_session_management"
        conf = {
            "action": "create_session",
            "timestamp": datetime.now().isoformat()
        }
        
        result = self.airflow_adapter.trigger_dag(dag_id, conf)
        return {
            "type": "task",
            "id": result.get("dag_run_id"),
            "status": "triggered",
            "dag_id": dag_id
        }
    
    def start_chat(self, session_id: str) -> Dict[str, Any]:
        """
        Начало чата через Airflow
        """
        dag_id = "chat_session_management"
        conf = {
            "action": "start_chat",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat()
        }
        
        result = self.airflow_adapter.trigger_dag(dag_id, conf)
        return {
            "type": "task", 
            "id": result.get("dag_run_id"),
            "status": "triggered",
            "dag_id": dag_id
        }
    
    def generate_followup_questions(self, session_id: str, prompt: str, embed_model_context: str) -> Dict[str, Any]:
        """
        Генерация наводящих вопросов через Airflow
        """
        dag_id = "chat_session_management"
        conf = {
            "action": "generate_followup_questions",
            "session_id": session_id,
            "prompt": prompt,
            "embed_context": embed_model_context,
            "timestamp": datetime.now().isoformat()
        }
        
        result = self.airflow_adapter.trigger_dag(dag_id, conf)
        return {
            "type": "task",
            "id": result.get("dag_run_id"), 
            "status": "triggered",
            "dag_id": dag_id
        }
    
    def add_context(self, session_id: str, correct: str, triggers: list, actions: list, modules: list) -> Dict[str, Any]:
        """
        Добавление контекста через Airflow
        """
        dag_id = "chat_session_management"
        conf = {
            "action": "add_context",
            "session_id": session_id,
            "correction": correct,
            "triggers": triggers,
            "actions": actions,
            "modules": modules,
            "timestamp": datetime.now().isoformat()
        }
        
        result = self.airflow_adapter.trigger_dag(dag_id, conf)
        return {
            "type": "task",
            "id": result.get("dag_run_id"),
            "status": "triggered", 
            "dag_id": dag_id
        }
    
    def generate_answer(self, session_id: str, prompt: str) -> Dict[str, Any]:
        """
        Генерация ответа через Airflow
        """
        dag_id = "chat_session_management"
        conf = {
            "action": "generate_answer",
            "session_id": session_id,
            "prompt": prompt,
            "timestamp": datetime.now().isoformat()
        }
        
        result = self.airflow_adapter.trigger_dag(dag_id, conf)
        return {
            "type": "task",
            "id": result.get("dag_run_id"),
            "status": "triggered",
            "dag_id": dag_id
        }
    
    def generate_result(self, session_id: str, triggers: list, actions: list) -> Dict[str, Any]:
        """
        Генерация результата через Airflow
        """
        dag_id = "chat_session_management"
        conf = {
            "action": "generate_result",
            "session_id": session_id,
            "triggers": triggers,
            "actions": actions,
            "timestamp": datetime.now().isoformat()
        }
        
        result = self.airflow_adapter.trigger_dag(dag_id, conf)
        return {
            "type": "task",
            "id": result.get("dag_run_id"),
            "status": "triggered",
            "dag_id": dag_id
        }
    
    def get_context(self, session_id: str) -> Dict[str, Any]:
        """
        Получение контекста (из базы данных, не требует Airflow)
        """
        # Эта операция может быть выполнена напрямую из базы данных
        # без участия Airflow, так как это чтение состояния
        from sqlalchemy.orm import sessionmaker
        from db_session_model import SessionMessage
        from project.database.main import get_engine  # используем существующее подключение
        
        engine = get_engine()
        SessionLocal = sessionmaker(bind=engine)
        db = SessionLocal()
        
        try:
            # Получаем последние сообщения из сессии
            messages = db.query(SessionMessage).filter(
                SessionMessage.session_id == uuid.UUID(session_id)
            ).order_by(SessionMessage.timestamp.desc()).limit(10).all()
            
            context_content = []
            for msg in reversed(messages):  # в хронологическом порядке
                context_content.append({
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat() if msg.timestamp else None
                })
                
            return {
                "type": "context",
                "content": context_content
            }
        except Exception as e:
            return {
                "type": "error",
                "content": f"Ошибка получения контекста: {str(e)}"
            }
        finally:
            db.close()
    
    def demo(self, prompt: str, context: str) -> Dict[str, Any]:
        """
        Демонстрационный ответ через Airflow
        """
        dag_id = "demo_answer_dag"  # предполагаем существование такого DAG
        conf = {
            "action": "demo_answer",
            "prompt": prompt,
            "context": context,
            "timestamp": datetime.now().isoformat()
        }
        
        result = self.airflow_adapter.trigger_dag(dag_id, conf)
        return {
            "type": "task",
            "id": result.get("dag_run_id"),
            "status": "triggered",
            "dag_id": dag_id
        }


# Инициализация глобального экземпляра для совместимости с существующим кодом
airflow_worker = AirflowWorker()

# Функции для совместимости с существующим интерфейсом Celery
def create_task():
    return airflow_worker.create_task()

def start_chat(session_id: str):
    return airflow_worker.start_chat(session_id)

def generate_followup_questions(session_id: str, prompt: str, embed_model_context: str):
    return airflow_worker.generate_followup_questions(session_id, prompt, embed_model_context)

def add_context(session_id: str, correct: str, triggers: list, actions: list, modules: list):
    return airflow_worker.add_context(session_id, correct, triggers, actions, modules)

def generate_answer(session_id: str, prompt: str):
    return airflow_worker.generate_answer(session_id, prompt)

def generate_result(session_id: str, triggers: list, actions: list):
    return airflow_worker.generate_result(session_id, triggers, actions)

def get_context(session_id: str):
    return airflow_worker.get_context(session_id)

def demo(prompt: str, context: str):
    return airflow_worker.demo(prompt, context)

# Функция для проверки статуса задачи (заменяет AsyncResult в Celery)
def check_task_status(task_id: str, dag_id: str = "chat_session_management"):
    """
    Проверка статуса задачи в Airflow
    """
    try:
        # Извлекаем dag_run_id из task_id если это возможно
        # В реальном приложении формат может отличаться
        dag_run_id = task_id
        status_info = airflow_worker.airflow_adapter.get_dag_run_status(dag_id, dag_run_id)
        
        return {
            "status": status_info.get("state", "unknown"),
            "task_id": task_id,
            "dag_id": dag_id,
            "content": status_info
        }
    except Exception as e:
        return {
            "status": "error",
            "task_id": task_id,
            "error": str(e)
        }