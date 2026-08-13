from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from typing import List, Dict, Any, Optional
import jieba
import numpy as np
from config import settings


class VectorStore:
    def __init__(self):
        self.client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.collection_name = settings.QDRANT_COLLECTION
        self.vector_size = settings.QDRANT_VECTOR_SIZE
        self._ensure_collection()

    def _ensure_collection(self):
        collections = self.client.get_collections().collections
        exists = any(c.name == self.collection_name for c in collections)
        if not exists:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE
                )
            )

    def tokenize(self, text: str) -> List[str]:
        return list(jieba.cut(text))

    def search(self, query: str, top_k: Optional[int] = None,
               filter_type: Optional[str] = None) -> List[Dict[str, Any]]:
        if top_k is None:
            top_k = settings.QDRANT_TOP_K

        query_vector = self._get_query_vector(query)
        search_filter = None
        if filter_type:
            search_filter = Filter(
                must=[FieldCondition(key="type", match=MatchValue(value=filter_type))]
            )

        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k,
            query_filter=search_filter
        )

        return [
            {
                "id": r.id,
                "score": r.score,
                "payload": r.payload
            }
            for r in results
        ]

    def search_tables(self, query: str) -> List[Dict[str, Any]]:
        return self.search(query, top_k=settings.TABLE_RAG_STAGE1_TOPK, filter_type="table")

    def search_fields(self, query: str, table_names: List[str]) -> List[Dict[str, Any]]:
        results = self.search(query, top_k=settings.TABLE_RAG_STAGE2_TOPK, filter_type="field")
        if table_names:
            results = [
                r for r in results
                if r.get("payload", {}).get("table_name", "") in table_names
            ]
        return results

    def _get_query_vector(self, query: str) -> List[float]:
        tokens = self.tokenize(query)
        seed = sum(ord(c) for c in query) % 10000
        np.random.seed(seed)
        vector = np.random.randn(self.vector_size) * 0.1
        for token in tokens:
            token_seed = sum(ord(c) for c in token) % 10000
            np.random.seed(token_seed)
            vector += np.random.randn(self.vector_size) * 0.05
        vector = vector / np.linalg.norm(vector)
        return vector.tolist()

    def upsert_table(self, table_name: str, table_alias: str, description: str,
                     vector: Optional[List[float]] = None):
        if vector is None:
            vector = self._get_query_vector(f"{table_name} {table_alias} {description}")
        point = PointStruct(
            id=hash(table_name) % (10 ** 9),
            vector=vector,
            payload={
                "type": "table",
                "table_name": table_name,
                "table_alias": table_alias,
                "description": description
            }
        )
        self.client.upsert(collection_name=self.collection_name, points=[point])

    def upsert_field(self, table_name: str, field_name: str, field_alias: str,
                     description: str, data_type: str, vector: Optional[List[float]] = None):
        if vector is None:
            vector = self._get_query_vector(f"{table_name} {field_name} {field_alias} {description}")
        point = PointStruct(
            id=hash(f"{table_name}.{field_name}") % (10 ** 9),
            vector=vector,
            payload={
                "type": "field",
                "table_name": table_name,
                "field_name": field_name,
                "field_alias": field_alias,
                "description": description,
                "data_type": data_type
            }
        )
        self.client.upsert(collection_name=self.collection_name, points=[point])


vector_store = VectorStore()