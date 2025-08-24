import sys
from types import FunctionType
from typing import Optional, Sequence, Any, List
from sqlalchemy.engine import Row, Result
from sqlalchemy.orm import Session
from sqlalchemy import text
from functools import wraps


class BaseConnection:
    """
    Класс для подключения к базе данных и выполнения CRUD операций.
    """

    def __init__(self, model_class, engine):
        self.model_class = model_class
        self.engine = engine
        self.aggregates = ["AVG", "COUNT", "MAX", "MIN", "SUM"]
        self.conditions = ["AND", "OR"]

    def where(self, **kwargs):
        """
        Метод для добавления условий к запросу.
        :param kwargs: dict - условия для запроса
        :return: self - возвращает экземпляр класса для цепочки вызовов
        """
        self._where = """
            WHERE {conditions}
        """.format(conditions=" AND ".join([f"{k} = :{k}" for k in kwargs.keys()]))
        self._where_params = kwargs
        return self

    def connect(self, validate: bool = True):
        """
        Декоратор для подключения к базе данных и выполнения CRUD операций.
        :param validate: bool - если True, то будет выполняться валидация данных
        :return: decorator - декоратор для функции CRUD операции
        """

        def decorator(func):
            @wraps(func)
            def wrap(*args, **kwargs):
                _self = args[0]

                result = func(*args, **kwargs)

                if "where" in kwargs:
                    self.where(**kwargs["where"])

                if validate and self.model_class is not None:
                    self.validate_model(
                        self.model_class,
                        dict(tuple(zip(self.model_class.model_fields.keys(), result))),
                    )

                result_query = self.select_mode(result, func)

                return result_query

            return wrap

        return decorator

    @staticmethod
    def validate_model(model_class, data):
        """
        Валидация данных с помощью Pydantic модели.
        :param model_class: Pydantic модель для валидации
        :param data: dict - данные для валидации
        :return: dict - валидированные данные
        """
        try:
            return model_class.model_validate(data)
        except ValueError as e:
            raise ValueError(f"Validation failed for {model_class.__name__}: {e}")

    @staticmethod
    def mode(func: FunctionType) -> str:
        """
        Определяет режим операции CRUD на основе имени функции.
        :param func: функция, которую нужно проверить
        :return: str - режим операции CRUD
        """
        _name = func.__name__
        _mode = str(_name).split("_")[0]
        if _mode not in ["read", "create", "update", "delete", "search"]:
            raise ValueError(
                "Имя функции должно содержать в себе ['read','create','update','delete']"
            )
        else:
            return _mode

    def select_mode(self, data, func) -> Sequence[Row[Any]] | Exception | None | Result:
        """
        Выбирает режим операции CRUD и выполняет соответствующий метод.
        :param data: данные для операции CRUD
        :param func: функция, которую нужно выполнить
        :return: результат операции CRUD
        """
        mode = self.mode(func)
        _result = None
        match mode:
            case "read":
                _result = self.base_read()
            case "create":
                _result = self.base_insert(data)
            case "update":
                _result = self.base_update(data)
            case "delete":
                _result = self.base_delete(data)
            case "search":
                if isinstance(data, list):
                    _result = self.search_vector(data[0], data[1])
                else:
                    raise ValueError(
                        "Неверный формат данных для поиска в функции search vector"
                    )
        return _result

    def base_delete(self, data: dict):
        """
        Выполняет удаление данных из базы данных.
        :param data: dict - данные для удаления
        :return: None
        """
        with Session(autoflush=False, bind=self.engine) as session:
            try:
                session.execute(
                    text(f"""
                        DELETE FROM {self.model_class.repr_table_name()}
                        WHERE {", ".join([f"{k} = :{k}" for k in data.keys()])};
                    """),
                    {k: v for k, v in data.items()},
                )
                session.commit()
            except Exception as e:
                session.rollback()
                raise e

    def search_vector(self, embedding: List[float], k: int = 5):
        """
        Выполняет kNN - поиск по эмбеддингу.
        :param embedding: список чисел - вектор эмбеддинга
        :param k: количество ближайших соседей
        :return: результаты поиска по КОСИНУСНОМУ сходству
        """
        query = f"""
            SELECT *, 
                embedding <=> :embedding AS distance
            FROM {self.model_class.repr_table_name()}
            ORDER BY distance
            LIMIT :k;
        """

        with Session(bind=self.engine) as session:
            try:
                result = session.execute(
                    text(query), {"embedding": str(embedding), "k": k}
                )
                return result.fetchall()
            except Exception as e:
                session.rollback()
                raise e

    def base_read(self) -> Sequence[Row[Any]] | Exception:
        """
        Выполняет чтение данных из базы данных.
        :return: list[dict] - список словарей с данными из базы данных
        """
        with Session(autoflush=False, bind=self.engine) as session:
            try:
                if hasattr(self, "_where"):
                    result = session.execute(
                        text(
                            f"SELECT * from {self.model_class.repr_table_name()} {self._where}"
                        ),
                        self._where_params,
                    )
                else:
                    result = session.execute(
                        text(f"SELECT * from {self.model_class.repr_table_name()}")
                    )
                session.commit()
                return result.fetchall()
            except Exception as e:
                session.rollback()
                raise e

    def base_insert(self, values: tuple):
        if len(values) != len(self.model_class.model_fields.keys()):
            raise ValueError(
                f"Длина значений не соответствует числу полей таблицы.\n"
                f"Ожидалось: {len(self.model_class.model_fields.keys())}, получено: {len(values)}\n"
                f"Значения: {values}"
            )

        column_names = self.model_class.repr_col_names()
        placeholders = ", ".join([":p" + str(i) for i in range(len(values))])
        query = f"""
            INSERT INTO {self.model_class.repr_table_name()} {column_names}
            VALUES ({placeholders})
        """

        with Session(autoflush=False, bind=self.engine) as session:
            try:
                params = {f"p{i}": val for i, val in enumerate(values)}
                result = session.execute(text(query), params)
                session.commit()
                return result
            except Exception as e:
                session.rollback()
                raise e

    def base_update(self, values: tuple):
        _result = None
        if len(values) != len(self.model_class.model_fields.keys()):
            tb = sys.exc_info()[2]
            bexc = BaseException()
            bexc.add_note(f"""Длина значений не соответсвует числу фичей таблицы
                          {values}
                            {self.model_class.model_fields.keys()}""")

            raise bexc.with_traceback(tb)
        with Session(autoflush=False, bind=self.engine) as session:
            try:
                query = f"""
                        UPDATE {self.model_class.repr_table_name()}
                        SET {", ".join([f"{k} = :{k}" for k in self.model_class.model_fields.keys()])}
                        WHERE {self.model_class.get_id_key()} = '{values[0]}';
                    """

                params = {
                    k: v for k, v in zip(self.model_class.model_fields.keys(), values)
                }

                _result = session.execute(text(query), params)
                session.commit()

            except Exception as e:
                session.rollback()
                raise e

        return _result

    def base_commit(self, result):
        with Session(autoflush=False, bind=self.engine) as session:
            if result is not None:
                session.add(result)
            session.commit()
