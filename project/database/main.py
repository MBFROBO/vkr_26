from sqlalchemy import create_engine


def get_engine():
    address = '91.220.109.239'
    port = '5480'
    database = 'pgvector_db'
    password = 'postgres_ai_agent'
    user = 'postgres'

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

    address = '91.220.109.239'
    port = '5432'
    database = 'modula'
    password = 'admin'
    user = 'admin'

    connection_string = f'postgresql+psycopg2://{user}:{password}@{address}:{port}/{database}'

    engine = create_engine(connection_string,
        pool_recycle=3600,
        pool_pre_ping=True
    )

    return engine
