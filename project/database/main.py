from sqlalchemy import create_engine
import os

# ИИ агент креденталы
MODULA_AI_PG_ADDR = os.getenv('MODULA_AI_PG_ADDR')
MODULA_AI_PG_PORT = os.getenv('MODULA_AI_PG_PORT')
MODULA_AI_PG_DB = os.getenv('MODULA_AI_PG_DB')
MODULA_AI_GP_PSW = os.getenv('MODULA_AI_GP_PSW')
MODULA_AI_PG_USER = os.getenv('MODULA_AI_PG_USER')

# База данных Modula
MODULA_PG_ADDR = os.getenv('MODULA_PG_ADDR')
MODULA_PG_PORT  = os.getenv('MODULA_PG_PORT')
MODULA_PG_DB = os.getenv('MODULA_PG_DB')
MODULA_PG_PSW = os.getenv('MODULA_PG_PSW')
MODULA_PG_USER = os.getenv('MODULA_PG_USER')

def get_engine():
    """ 
        Коннект к базе данных ИИ агента
    """
    address  = MODULA_AI_PG_ADDR
    port     = MODULA_AI_PG_PORT
    database = MODULA_AI_PG_DB
    password = MODULA_AI_GP_PSW
    user     = MODULA_AI_PG_USER
    
    connection_string = f'postgresql+psycopg2://{user}:{password}@{address}:{port}/{database}'

    engine = create_engine(connection_string,
        pool_recycle=3600,
        pool_pre_ping=True
    )

    return engine

def get_enginge_modula():
    """
        Коннект к базе данных модула
    """

    address  = MODULA_PG_ADDR
    port     = MODULA_PG_PORT
    database = MODULA_PG_DB
    password = MODULA_PG_PSW
    user     = MODULA_PG_USER

    connection_string = f'postgresql+psycopg2://{user}:{password}@{address}:{port}/{database}'

    engine = create_engine(connection_string,
        pool_recycle=3600,
        pool_pre_ping=True
    )

    return engine
