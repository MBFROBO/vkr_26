from project.model import Model
import pytest


@pytest.fixture
def model():
    """Fixture to create an instance of the Model class."""
    return Model()


@pytest.fixture
def prompt():
    return """
        Я хочу решить задачу связи процессов google drive и yandex tracker. 
        Какие варианты ты можешь мне предложить?
    """



def test_model_initialization(model):
    """
        Test the initialization of the Model class.
    """
    assert model is not None
    assert model.context_manager is not None
    assert model.connect_llm is not None
    assert model.embedding is not None


def test_model_response(model, prompt):
    """
        Test getting the context from the Model class.
    """
    response = model.get_context(prompt)