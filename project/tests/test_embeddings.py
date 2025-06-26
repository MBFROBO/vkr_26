from project.model import Embedding
import numpy as np
import pytest


@pytest.fixture
def embeddings():
    """Fixture to create an instance of the Embeddings class."""
    return Embedding()


def test_load_chunks_and_embeddings(embeddings):
    """Test loading chunks and embeddings."""
    chunks, embeddings_data = embeddings.chunks, embeddings.embeddings

    assert isinstance(chunks, list)
    assert isinstance(embeddings_data, np.ndarray)
    assert len(chunks) == len(embeddings_data)
