import json
import numpy as np
import torch
from typing import List, Tuple, Dict
from sentence_transformers import SentenceTransformer, util


class Embedding:
    def load_chunks_and_embeddings(
        self, chunks_path: str, embeddings_path: str
    ) -> Tuple[List[Dict], np.ndarray]:
        chunks = []
        with open(chunks_path, "r", encoding="utf-8") as f:
            for line in f:
                chunks.append(json.loads(line))

        embeddings = []
        with open(embeddings_path, "r", encoding="utf-8") as f:
            for line in f:
                embeddings.append(json.loads(line)["embedding"])

        return chunks, np.array(embeddings)

    def search_chunks(
        self,
        query: str,
        model: SentenceTransformer,
        chunks: List[Dict],
        embeddings: np.ndarray,
        top_k: int = 5,
    ) -> List[Dict]:
        query_embedding = model.encode(query, convert_to_tensor=True)

        # Приводим query_embedding к float32
        if query_embedding.dtype != torch.float32:
            query_embedding = query_embedding.type(torch.float32)

        # Приводим embeddings к float32 (torch tensor)
        embeddings_tensor = torch.tensor(embeddings, dtype=torch.float32)

        similarities = util.cos_sim(query_embedding, embeddings_tensor)[0]
        top_results = np.argpartition(-similarities.cpu().numpy(), range(top_k))[:top_k]
        sorted_results = sorted(top_results, key=lambda i: -similarities[i].item())

        results = []
        for idx in sorted_results:
            results.append(
                {
                    "text": chunks[idx]["text"],
                    "similarity": float(similarities[idx].item()),
                }
            )

        return results
