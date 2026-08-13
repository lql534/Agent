from typing import Dict, Any, List
from rag.vector_store import vector_store
from rag.cell_search import cell_search
from rag.reranker import reranker
from config import settings


class TableRAG:
    def __init__(self):
        self.vector_store = vector_store
        self.cell_search = cell_search
        self.reranker = reranker
        self.stage1_topk = settings.TABLE_RAG_STAGE1_TOPK
        self.stage2_topk = settings.TABLE_RAG_STAGE2_TOPK
        self.vector_weight = settings.TABLE_RAG_VECTOR_WEIGHT
        self.cell_weight = settings.TABLE_RAG_CELL_WEIGHT
        self.m_schema_validate = settings.TABLE_RAG_M_SCHEMA_VALIDATE

    def retrieve_tables(self, query: str) -> List[Dict[str, Any]]:
        vector_results = self.vector_store.search_tables(query)
        cell_results = self.cell_search.search(query, top_k=self.stage1_topk)

        hybrid_results = self.reranker.hybrid_rerank(
            query=query,
            vector_results=vector_results,
            cell_results=cell_results,
            top_k=self.stage1_topk,
            vector_weight=self.vector_weight
        )

        tables = []
        for r in hybrid_results:
            payload = r.get("payload", r)
            table_info = {
                "table_name": payload.get("table_name", ""),
                "table_alias": payload.get("table_alias", ""),
                "description": payload.get("description", ""),
                "relevance_score": r.get("score", 0.0),
                "fields": [],
                "metadata": {}
            }
            if self.m_schema_validate:
                table_info = self._validate_table(table_info)
            tables.append(table_info)

        return self.reranker.rerank(query, tables, top_k=self.stage1_topk)

    def retrieve_fields(self, query: str, tables: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        table_names = [t.get("table_name", "") for t in tables] if tables else None

        vector_results = self.vector_store.search_fields(
            query, table_names or []
        )
        cell_results = self.cell_search.search(
            query, table_names=table_names, top_k=self.stage2_topk
        )

        hybrid_results = self.reranker.hybrid_rerank(
            query=query,
            vector_results=vector_results,
            cell_results=cell_results,
            top_k=self.stage2_topk,
            vector_weight=self.vector_weight
        )

        fields = []
        for r in hybrid_results:
            payload = r.get("payload", r)
            field_info = {
                "field_name": payload.get("field_name", ""),
                "field_alias": payload.get("field_alias", ""),
                "data_type": payload.get("data_type", "string"),
                "description": payload.get("description", ""),
                "relevance_score": r.get("score", 0.0),
                "is_primary_key": payload.get("is_primary_key", False),
                "is_foreign_key": payload.get("is_foreign_key", False),
                "ref_table": payload.get("ref_table", ""),
                "metadata": {}
            }
            if self.m_schema_validate:
                field_info = self._validate_field(field_info)
            fields.append(field_info)

        return self.reranker.rerank(query, fields, top_k=self.stage2_topk)

    def retrieve_all(self, query: str) -> Dict[str, Any]:
        tables = self.retrieve_tables(query)
        fields = self.retrieve_fields(query, tables)
        return {"tables": tables, "fields": fields}

    def _validate_table(self, table_info: Dict[str, Any]) -> Dict[str, Any]:
        if not table_info.get("table_name"):
            table_info["table_name"] = "unknown_table"
        if not table_info.get("description"):
            table_info["description"] = f"表 {table_info['table_name']}"
        return table_info

    def _validate_field(self, field_info: Dict[str, Any]) -> Dict[str, Any]:
        if not field_info.get("field_name"):
            field_info["field_name"] = "unknown_field"
        if not field_info.get("data_type"):
            field_info["data_type"] = "string"
        if not field_info.get("description"):
            field_info["description"] = f"字段 {field_info['field_name']}"
        return field_info


table_rag = TableRAG()