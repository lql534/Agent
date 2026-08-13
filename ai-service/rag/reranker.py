from typing import List, Dict, Any
import numpy as np
from openai import OpenAI
from config import settings


class Reranker:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL
        )

    def rerank(self, query: str, candidates: List[Dict[str, Any]],
               top_k: int = 5) -> List[Dict[str, Any]]:
        if not candidates:
            return []
        if len(candidates) <= top_k:
            return sorted(candidates, key=lambda x: x.get("score", 0), reverse=True)

        candidates_desc = "\n".join([
            f"{i}: {c.get('payload', c).get('table_name', c.get('table_name', ''))} "
            f"- {c.get('payload', c).get('description', c.get('description', ''))}"
            for i, c in enumerate(candidates)
        ])

        messages = [
            {"role": "system", "content": (
                "你是一个检索结果重排序专家。根据用户查询对候选结果进行相关性排序。\n"
                "输出 JSON 格式: {\"ranked_indices\": [按相关性排序的索引列表], \"reasoning\": \"排序理由\"}"
            )},
            {"role": "user", "content": f"查询: {query}\n\n候选结果:\n{candidates_desc}"}
        ]

        try:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                temperature=0.0,
                max_tokens=1024,
                response_format={"type": "json_object"}
            )
            import json
            result = json.loads(response.choices[0].message.content)
            indices = result.get("ranked_indices", [])
            ranked = [candidates[i] for i in indices if i < len(candidates)]
            return ranked[:top_k]
        except Exception:
            return sorted(candidates, key=lambda x: x.get("score", 0), reverse=True)[:top_k]

    def hybrid_rerank(self, query: str, vector_results: List[Dict[str, Any]],
                      cell_results: List[Dict[str, Any]], top_k: int = 5,
                      vector_weight: float = 0.6) -> List[Dict[str, Any]]:
        cell_weight = 1.0 - vector_weight

        merged = {}
        for r in vector_results:
            key = r.get("payload", r).get("table_name", r.get("id", ""))
            merged[key] = {
                "score": r.get("score", 0) * vector_weight,
                "source": "vector",
                "data": r
            }

        for r in cell_results:
            key = r.get("table_name", "")
            if key in merged:
                merged[key]["score"] += r.get("score", 0) * cell_weight * 0.1
                merged[key]["source"] = "hybrid"
            else:
                merged[key] = {
                    "score": r.get("score", 0) * cell_weight * 0.1,
                    "source": "cell",
                    "data": r
                }

        sorted_results = sorted(merged.items(), key=lambda x: x[1]["score"], reverse=True)
        return [item[1]["data"] for item in sorted_results[:top_k]]


reranker = Reranker()