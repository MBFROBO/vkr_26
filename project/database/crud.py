from .main import get_engine
from .model import Session_metrics
from .connect import BaseConnection
# from sqlalchemy import text
engine = get_engine()
conn_session_metrics = BaseConnection(Session_metrics, engine = engine)


class crud:

    @conn_session_metrics.connect(validate=True)
    def update_session_metrics(self, data):
        pass
    
    @conn_session_metrics.connect(validate=True)
    def create_session_metrics(self, data):
        pass
    
    @conn_session_metrics.connect(validate=False)
    def delete_session_metrics(self, data):
        pass
    
    @conn_session_metrics.connect(validate=False)
    def read_session_metrics(self, session_id: int | None = None):
        return None
    
