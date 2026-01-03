"""
Пример DAG для Airflow, управляющего сессией чата
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.bash_operator import BashOperator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import uuid
import json
from db_session_model import Session as DBSession, SessionMessage

# Настройка подключения к базе данных
DATABASE_URL = "postgresql://user:password@localhost/dbname"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

default_args = {
    'owner': 'data_team',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'chat_session_management',
    default_args=default_args,
    description='DAG для управления сессией чата',
    schedule_interval=None,  # Запускается вручную или через API
    catchup=False,
    tags=['chat', 'session', 'llm']
)

def create_session(**context):
    """
    Создание новой сессии в базе данных
    """
    db = SessionLocal()
    try:
        # Создаем новую сессию
        new_session = DBSession(
            status='active',
            user_data={'created_via': 'airflow'}
        )
        db.add(new_session)
        db.commit()
        db.refresh(new_session)
        
        # Сохраняем session_id в XCom для использования в других задачах
        context['task_instance'].xcom_push(key='session_id', value=str(new_session.session_id))
        
        print(f"Создана сессия с ID: {new_session.session_id}")
        return str(new_session.session_id)
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def start_chat(**context):
    """
    Начало чата - добавление приветственного сообщения
    """
    # Получаем session_id из XCom
    session_id = context['task_instance'].xcom_pull(task_ids='create_session_task', key='session_id')
    
    db = SessionLocal()
    try:
        # Добавляем приветственное сообщение от ассистента
        welcome_message = SessionMessage(
            session_id=uuid.UUID(session_id),
            role='assistant',
            content='Здравствуйте, какую задачу я могу решить для Вас?',
            metadata={'message_type': 'welcome'}
        )
        db.add(welcome_message)
        db.commit()
        
        print(f"Добавлено приветственное сообщение в сессию {session_id}")
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def process_user_message(**context):
    """
    Обработка пользовательского сообщения
    """
    # Получаем session_id из XCom
    session_id = context['task_instance'].xcom_pull(task_ids='create_session_task', key='session_id')
    
    # Получаем сообщение пользователя из параметров DAG
    ti = context['task_instance']
    user_message = ti.xcom_pull(task_ids='receive_user_message_task') if 'receive_user_message_task' in str(ti.task_ids) else "Тестовое сообщение"
    
    db = SessionLocal()
    try:
        # Добавляем сообщение пользователя
        user_msg = SessionMessage(
            session_id=uuid.UUID(session_id),
            role='user',
            content=user_message,
            metadata={'processed_by': 'airflow_dag'}
        )
        db.add(user_msg)
        db.commit()
        
        print(f"Обработано пользовательское сообщение в сессии {session_id}")
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def generate_response(**context):
    """
    Генерация ответа от ассистента
    """
    # Получаем session_id из XCom
    session_id = context['task_instance'].xcom_pull(task_ids='create_session_task', key='session_id')
    
    # Здесь должна быть логика вызова LLM для генерации ответа
    # Для примера используем заглушку
    ai_response = "Это автоматически сгенерированный ответ от ассистента."
    
    db = SessionLocal()
    try:
        # Добавляем ответ ассистента
        assistant_msg = SessionMessage(
            session_id=uuid.UUID(session_id),
            role='assistant',
            content=ai_response,
            metadata={'generated_by': 'llm_model'}
        )
        db.add(assistant_msg)
        db.commit()
        
        print(f"Сгенерирован ответ от ассистента в сессии {session_id}")
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def log_task_status(**context):
    """
    Логирование статуса задачи
    """
    task_instance = context['task_instance']
    dag_run = context['dag_run']
    
    db = SessionLocal()
    try:
        from db_session_model import LogEntry
        
        log_entry = LogEntry(
            level='INFO',
            message=f"Task {task_instance.task_id} completed successfully in DAG run {dag_run.run_id}",
            module='airflow_dag',
            session_id=None,  # Может быть связано с конкретной сессией
            task_id=task_instance.task_id,
            metadata={
                'dag_id': context['dag'].dag_id,
                'execution_date': str(context['execution_date']),
                'state': task_instance.state
            }
        )
        db.add(log_entry)
        db.commit()
        
        print(f"Logged task status for {task_instance.task_id}")
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

# Определение задач
create_session_task = PythonOperator(
    task_id='create_session_task',
    python_callable=create_session,
    dag=dag,
)

start_chat_task = PythonOperator(
    task_id='start_chat_task',
    python_callable=start_chat,
    dag=dag,
)

process_user_message_task = PythonOperator(
    task_id='process_user_message_task',
    python_callable=process_user_message,
    dag=dag,
)

generate_response_task = PythonOperator(
    task_id='generate_response_task',
    python_callable=generate_response,
    dag=dag,
)

log_status_task = PythonOperator(
    task_id='log_status_task',
    python_callable=log_task_status,
    trigger_rule='all_done',  # Выполняется всегда, когда другие задачи завершены
    dag=dag,
)

# Определение порядка выполнения задач
create_session_task >> start_chat_task >> process_user_message_task >> generate_response_task
[start_chat_task, process_user_message_task, generate_response_task] >> log_status_task