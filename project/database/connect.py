from sqlalchemy.orm import Session
from sqlalchemy import text
from functools import wraps


class BaseConnection:
    def __init__(self, model_class, engine):
        self.model_class = model_class
        self.engine = engine

    def connect(self, validate: bool = True):
        def decorator(func):
            @wraps(func)
            def wrap(*args, **kwargs):
                _self = args[0]

                result = func(*args, **kwargs)

                if validate and _self.model_class is not None:
                    self.validate_model(_self.model_class, result)

                result_query = self.select_mode(result, func)

                return result_query

            return wrap

        return decorator

    @staticmethod
    def validate_model(model_class, data):
        try:
            return model_class.model_validate(data)
        except ValueError as e:
            raise ValueError(f"Validation failed for {model_class.__name__}: {e}")

    @staticmethod
    def mode(func):
        _name = func.__name__
        _mode = str(_name).split("_")[0]
        if _mode not in ["read", "create", "update", "delete"]:
            raise ValueError(
                "Имя функции должно содержать в себе ['read','create','update','delete']"
            )
        else:
            return _mode

    def select_mode(self, query, func) -> list[dict] | None:
        mode = self.mode(func)
        _result = None
        match mode:
            case "read":
                _result = self.base_read()
            case "crate":
                pass
            case "update":
                pass
            case "delete":
                pass

        return _result

    def base_read(self):
        _result = None
        with Session(autoflush=False, bind=self.engine) as session:
            try:
                _result = session.execute(
                    text(f"SELECT * from {self.model_class.repr_table()}")
                )
            except Exception as e:
                session.rollback()
                raise e
        return _result

    def base_commit(self, result):
        with Session(autoflush=False, bind=self.engine) as session:
            if result is not None:
                session.add(result)
            session.commit()
