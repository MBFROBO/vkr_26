import json
import numpy as np
import pandas as pd
import torch

from typing import List, Tuple, Dict
from sentence_transformers import SentenceTransformer, util
from .connect import Connect_LLM
# from openai.embeddings_utils import get_embedding, cosine_similarity
from pathlib import Path
from .settings import CHUNCKS_PATH, EMBEDDINGS_PATH, EMBEDDINGS_OPENAI_PATH


class Embedding(Connect_LLM):
    """
    Класс для работы с эмбеддингами и поиском по ним
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", openai_model: str = None):
        if openai_model is None:
            self.model = SentenceTransformer(model_name)
            self.chunks, self.embeddings = self.load_chunks_and_embeddings(
                CHUNCKS_PATH, EMBEDDINGS_PATH
            )
        else:
            self.model = Connect_LLM()._connect()
            self.model_name = openai_model

    def load_chunks_and_embeddings(
        self, chunks_path: str, embeddings_path: str
    ) -> Tuple[List[Dict], np.ndarray]:
        """
        Загружает чанки и эмбеддинги из файлов.
        """
        chunks = []
        with open(
            Path(__file__).parent.absolute() / chunks_path, "r", encoding="utf-8"
        ) as f:
            for line in f:
                chunks.append(json.loads(line))

        embeddings = []
        with open(
            Path(__file__).parent.absolute() / embeddings_path, "r", encoding="utf-8"
        ) as f:
            for line in f:
                embeddings.append(json.loads(line)["embedding"])

        return chunks, np.array(embeddings)

    def search_chunks(
        self,
        query: str,
        top_k: int = 5,
    ) -> List[Dict]:
        """
        Выполняет поиск по эмбеддингам и возвращает топ-K результатов.
        """
        query_embedding = self.model.encode(query, convert_to_tensor=True)

        if query_embedding.dtype != torch.float32:
            query_embedding = query_embedding.type(torch.float32)

        embeddings_tensor = torch.tensor(self.embeddings, dtype=torch.float32)

        similarities = util.cos_sim(query_embedding, embeddings_tensor)[0]
        top_results = np.argpartition(-similarities.cpu().numpy(), range(top_k))[:top_k]
        sorted_results = sorted(top_results, key=lambda i: -similarities[i].item())

        results = []
        for idx in sorted_results:
            results.append(
                {
                    "text": self.chunks[idx]["text"],
                    "similarity": float(similarities[idx].item()),
                }
            )

        return results

    @staticmethod
    def save_embeddings(
        embeddings: pd.DataFrame, path: str = EMBEDDINGS_OPENAI_PATH
    ) -> None:
        """
        Сохраняет эмбеддинги в файл.
        """

        with open(Path(__file__).parent.absolute() / path, "w", encoding="utf-8") as f:
            for _, row in embeddings.iterrows():
                struct = {
                    "id": row.get("id", None),
                    "source": row.get("source", None),
                    "text": row["text"],
                    "embedding": row["embedding"].tolist(),
                }
                f.write(json.dumps(struct, ensure_ascii=False) + "\n")

    def create_embeddings_openai(self, texts: List[Dict]) -> np.ndarray:
        """
        Создает эмбеддинги для списка текстов с использованием OpenAI API.
        """
        embeddings = []
        for text in texts:
            embedding = self.openai_embeddings(text["text"])
            struct = {
                "id": text.get("id", None),
                "source": text.get("source", None),
                "text": text["text"],
                "embedding": embedding,
            }
            embeddings.append(struct)

        return pd.DataFrame(embeddings)

    def openai_embeddings(self, prompt: str) -> List[float]:
        """
        Получает эмбеддинг для заданного текста с использованием OpenAI API.
        """
        response = self.model.embeddings.create(
            input=prompt, model="Qwen/Qwen3-Embedding-8B"
        )

        return response.data[0].embedding

    def search_chunks_openai(self, df, product_description, n=3, pprint=True):
        """
        Выполняет поиск похожих документов на основе эмбеддингов с помощью OpenAI API.
        """
        embedding = get_embedding(product_description, model="text-embedding-3-small")
        df["similarities"] = df.ada_embedding.apply(
            lambda x: cosine_similarity(x, embedding)
        )
        res = df.sort_values("similarities", ascending=False).head(n)
        return res
