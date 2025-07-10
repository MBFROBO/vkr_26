from fastapi import FastAPI
from sentence_transformers import SentenceTransformer
import torch

app = FastAPI()

model = SentenceTransformer("qwen3-embed-onnx")


@app.post("/embed")
async def embed(texts: list[str]):
    """
    Получает список строк, возвращает их эмбеддинги.
    Пример запроса:
        {"texts": ["What is the capital of China?", "Explain gravity"]}
    """
    embeddings = model.encode(texts, convert_to_tensor=True, device='cuda' if torch.cuda.is_available() else 'cpu')
    return {"embeddings": embeddings.tolist()}