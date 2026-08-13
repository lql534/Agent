from elasticsearch import Elasticsearch
from typing import List, Dict, Any, Optional
import jieba
from config import settings


class CellSearch:
    def __init__(self):
        self.client = Elasticsearch(f"http://{settings.ES_HOST}:{settings.ES_PORT}")
        self.index_name = settings.ES_INDEX
        self._ensure_index()

    def _ensure_index(self):
        if not self.client.indices.exists(index=self.index_name):
            self.client.indices.create(
                index=self.index_name,
                body={
                    "settings": {"number_of_shards": 1, "number_of_replicas": 0},
                    "mappings": {
                        "properties": {
                            "table_name": {"type": "keyword"},
                            "field_name": {"type": "keyword"},
                            "cell_value": {"type": "text", "analyzer": "standard"},
                            "row_id": {"type": "keyword"},
                            "timestamp": {"type": "date"}
                        }
                    }
                }
            )

    def search(self, query: str, table_names: Optional[List[str]] = None,
               top_k: int = 10) -> List[Dict[str, Any]]:
        tokens = list(jieba.cut(query))
        search_query = " ".join(tokens)

        body = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"cell_value": {"query": search_query, "operator": "or"}}}
                    ]
                }
            },
            "size": top_k
        }

        if table_names:
            body["query"]["bool"]["filter"] = [
                {"terms": {"table_name": table_names}}
            ]

        results = self.client.search(index=self.index_name, body=body)
        return [
            {
                "table_name": hit["_source"]["table_name"],
                "field_name": hit["_source"]["field_name"],
                "cell_value": hit["_source"]["cell_value"],
                "score": hit["_score"]
            }
            for hit in results["hits"]["hits"]
        ]

    def index_cell(self, table_name: str, field_name: str, cell_value: str,
                   row_id: str = ""):
        doc = {
            "table_name": table_name,
            "field_name": field_name,
            "cell_value": str(cell_value),
            "row_id": row_id
        }
        self.client.index(index=self.index_name, document=doc)

    def index_cells_batch(self, cells: List[Dict[str, Any]]):
        for cell in cells:
            self.index_cell(
                table_name=cell.get("table_name", ""),
                field_name=cell.get("field_name", ""),
                cell_value=cell.get("cell_value", ""),
                row_id=cell.get("row_id", "")
            )


cell_search = CellSearch()