# import json
# import numpy as np
# import torch

# from typing import List, Tuple, Dict
# # from sentence_transformers import SentenceTransformer, util
# from pathlib import Path
# from .settings import CHUNCKS_PATH, EMBEDDINGS_PATH


# class Embedding:
#     """
#     Класс для работы с эмбеддингами и поиском по ним
#     """

#     def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
#         self.model = SentenceTransformer(model_name)
#         self.chunks, self.embeddings = self.load_chunks_and_embeddings(
#             CHUNCKS_PATH, EMBEDDINGS_PATH
#         )

#     def load_chunks_and_embeddings(
#         self, chunks_path: str, embeddings_path: str
#     ) -> Tuple[List[Dict], np.ndarray]:
#         """
#         Загружает чанки и эмбеддинги из файлов.
#         """
#         chunks = []
#         with open(
#             Path(__file__).parent.absolute() / chunks_path, "r", encoding="utf-8"
#         ) as f:
#             for line in f:
#                 chunks.append(json.loads(line))

#         embeddings = []
#         with open(
#             Path(__file__).parent.absolute() / embeddings_path, "r", encoding="utf-8"
#         ) as f:
#             for line in f:
#                 embeddings.append(json.loads(line)["embedding"])

#         return chunks, np.array(embeddings)

#     def search_chunks(
#         self,
#         query: str,
#         top_k: int = 5,
#     ) -> List[Dict]:
#         """
#         Выполняет поиск по эмбеддингам и возвращает топ-K результатов.
#         """
#         query_embedding = self.model.encode(query, convert_to_tensor=True)

#         if query_embedding.dtype != torch.float32:
#             query_embedding = query_embedding.type(torch.float32)

#         embeddings_tensor = torch.tensor(self.embeddings, dtype=torch.float32)

#         similarities = util.cos_sim(query_embedding, embeddings_tensor)[0]
#         top_results = np.argpartition(-similarities.cpu().numpy(), range(top_k))[:top_k]
#         sorted_results = sorted(top_results, key=lambda i: -similarities[i].item())

#         results = []
#         for idx in sorted_results:
#             results.append(
#                 {
#                     "text": self.chunks[idx]["text"],
#                     "similarity": float(similarities[idx].item()),
#                 }
#             )

#         return results
