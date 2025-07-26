from project.model import Embedding
from project.database import crud
import pandas as pd

import numpy as np
import pytest
from project.worker_embedding import create_embedding
import requests


@pytest.fixture
def embeddings():
    """Fixture to create an instance of the Embeddings class."""
    return Embedding()

@pytest.fixture(name = 'text')
def text():
    return """
        Я хочу создать файл на google drive
        """

@pytest.fixture(name = "text_action")
def text_action():
    return """
        Я хочу создать новую задачу в CRM Bitrix24
        """

@pytest.fixture(name = 'crud_fixture')
def crud_fixture():
    return crud()

def test_create_embeddings():
    """Test creating embeddings with OpenAI model."""
    data = {
        "text": ["Привет", "Как дела?"]
    }
    
    embeddings_data = requests.post("http://127.0.0.1:8004/create_embedding",
                                    data = data
                                    )
    print(embeddings_data)

def test_save_embeddings(embeddings_huggingface):
    texts = [
        {"text": "Я хочу создать файл на google drive а затем скачать его на компьютер"},
        {"text": "Как мне создать папку в Google Drive?"},
        {"text": "Какие есть способы синхронизации Google Drive с компьютером?"}
    ]

    embeddings_data = embeddings_huggingface.create_embeddings_openai(texts)
    embeddings_huggingface.save_embeddings(embeddings_data)

def test_load_chunks_and_embeddings(embeddings):
    """Test loading chunks and embeddings."""
    chunks, embeddings_data = embeddings.chunks, embeddings.embeddings
    print()
    assert isinstance(chunks, list)
    assert isinstance(embeddings_data, np.ndarray)
    assert len(chunks) == len(embeddings_data)

def test_convert_embeddings(text):
    """
        Преобразуем текст в эмбеддинги
    """
    result = Embedding().to_embeddings(text)
    print(result, len(result))
    assert (len(result)) == 384

def test_search_chunks(text, crud_fixture):
    """
        Создаём и ищем эмбеддинги по базе данных Postgresql
    """
    result_embedding = Embedding().to_embeddings(text)
    crud_search = crud_fixture.search_apidocs(result_embedding, 5)

    df = pd.DataFrame(crud_search)

    print(df)
    print(df['content'].ravel())

def test_search_actions(text_action, crud_fixture):

    result_embedding = Embedding().to_embeddings(text_action)
    crud_search = crud_fixture.search_actions(result_embedding, 5)

    df = pd.DataFrame(crud_search)

    print(df['description'], df['distance'])
