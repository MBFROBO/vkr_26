import os
import time
from .model import Model
from celery import Celery




celery = Celery(__name__)
celery.conf.broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379")
celery.conf.result_backend = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379")


@celery.task(name="create_task")
def create_task():
    model = Model()
    return model

@celery.task(name="generate_followup_questions")
def generate_followup_questions(model: Model, prompt: str) -> dict:
    questions = model(prompt)
    return {"step": "questions", "questions": questions.split('\n')}

@celery.task(name="generate_summary")
def generate_summary(model: Model) -> dict:
    summary = model.init_message_generate()
    return {"step": "summary", "summary": summary}

@celery.task(name="generate_answer")
def generate_answer(model: Model, question: str, context: str) -> dict:
    answer = model.generate_answer(question, context)
    return {"step": "answer", "answer": answer}