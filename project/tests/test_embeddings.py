from project.model import Embedding
import pandas as pd
import numpy as np
import pytest
from project.worker_embedding import create_embedding
import requests


@pytest.fixture
def embeddings():
    """Fixture to create an instance of the Embeddings class."""
    return Embedding()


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

def test_search_chunks(embeddings, embeddings_qwen):
    """Test searching for chunks."""
    query = "Я хочу создать файл на google drive а затем скачать его на компьютер"
    top_k = 3
    
    results = embeddings.search_chunks(query, top_k)
    # results_qwen = embeddings_qwen.search_chunks(query, top_k)
    
    assert isinstance(results, list)
    assert len(results) <= top_k
    assert all(isinstance(result, dict) for result in results)

    assert isinstance(results_qwen, list)
    assert len(results_qwen) <= top_k
    assert all(isinstance(results_qwen, dict) for result in results)
    
    print("Search results: ", *results, sep="\n\n")
    print("Search results Qwen: ", *results_qwen, sep="\n\n")
    print("Search results similarities: ")
    print(*[f"{r['similarity']} | {rq['similarity']}" for r, rq in zip(results, results_qwen)], sep="\n")