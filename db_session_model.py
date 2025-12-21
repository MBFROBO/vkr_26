"""
Модель сессий для хранения в базе данных
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()

class Session(Base):
    """
    Модель сессии пользователя
    """
    __tablename__ = "sessions"

    session_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String(50), default='active')
    user_data = Column(JSON)  # Дополнительные данные пользователя
    
    # Связь с сообщениями сессии
    messages = relationship("SessionMessage", back_populates="session")

class SessionMessage(Base):
    """
    Модель сообщения в сессии
    """
    __tablename__ = "session_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey('sessions.session_id'))
    role = Column(String(20))  # 'user', 'assistant', 'system'
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSON)  # Дополнительные метаданные
    
    # Связь с сессией
    session = relationship("Session", back_populates="messages")

class LogEntry(Base):
    """
    Модель записи лога
    """
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    level = Column(String(20))
    message = Column(Text)
    module = Column(String(100))
    timestamp = Column(DateTime, default=datetime.utcnow)
    session_id = Column(UUID(as_uuid=True))
    task_id = Column(String(100))
    metadata = Column(JSON)

class SystemConfig(Base):
    """
    Модель системной конфигурации
    """
    __tablename__ = "system_configs"

    key = Column(String(100), primary_key=True)
    value = Column(Text)
    description = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PromptTemplate(Base):
    """
    Модель шаблона промпта
    """
    __tablename__ = "prompts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100))
    content = Column(Text)
    type = Column(String(50))  # 'system', 'user', 'assistant'
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)