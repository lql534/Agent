import asyncio
import json
from typing import Dict, Any, List
from openai import OpenAI
from agent.system_prompt import NL2SQL_SYSTEM_PROMPT
from config import settings


class NL2SQLAgent:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL
        )
        self.rewrite_enabled = settings.NL2SQL_REWRITE_ENABLED
        self.field_rerank_topk = settings.NL2SQL_FIELD_RERANK_TOPK

    async def generate_sql(self, query: str, tables: List[Dict[str, Any]],
                           fields: List[Dict[str, Any]]) -> Dict[str, Any]:
        if self.rewrite_enabled:
            rewrite_task = self._rewrite_query(query)
            rerank_task = self._rank_fields(query, fields)
            rewritten_query, ranked_fields = await asyncio.gather(
                rewrite_task, rerank_task
            )
            final_query = rewritten_query.get("rewritten_query", query)
            final_fields = ranked_fields[:self.field_rerank_topk]
        else:
            final_query = query
            final_fields = fields

        sql_result = await self._generate_sql_internal(final_query, tables, final_fields)
        return sql_result

    async def _rewrite_query(self, query: str) -> Dict[str, Any]:
        messages = [
            {"role": "system", "content": (
                "你是一个查询改写专家。将用户的模糊问题改写为精确的数据查询描述。\n"
                "输出 JSON 格式: {\"rewritten_query\": \"改写后的查询\", \"entities\": [\"实体列表\"], "
                "\"metrics\": [\"指标列表\"], \"time_range\": \"时间范围\"}"
            )},
            {"role": "user", "content": query}
        ]

        try:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                temperature=0.0,
                max_tokens=1024,
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content)
        except Exception:
            return {"rewritten_query": query}

    async def _rank_fields(self, query: str, fields: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not fields:
            return []

        fields_desc = "\n".join([
            f"{i+1}. {f.get('field_name', '')} ({f.get('field_alias', '')}): {f.get('description', '')}"
            for i, f in enumerate(fields)
        ])

        messages = [
            {"role": "system", "content": (
                "你是一个字段精排专家。根据用户查询，对候选字段进行相关性排序。\n"
                "输出 JSON 格式: {\"ranked_indices\": [按相关性排序的字段索引列表]}"
            )},
            {"role": "user", "content": f"查询: {query}\n\n候选字段:\n{fields_desc}"}
        ]

        try:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                temperature=0.0,
                max_tokens=512,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
            indices = result.get("ranked_indices", [])
            return [fields[i] for i in indices if i < len(fields)]
        except Exception:
            return fields

    async def _generate_sql_internal(self, query: str, tables: List[Dict[str, Any]],
                                     fields: List[Dict[str, Any]]) -> Dict[str, Any]:
        schema_desc = self._build_schema_description(tables, fields)

        messages = [
            {"role": "system", "content": NL2SQL_SYSTEM_PROMPT},
            {"role": "user", "content": (
                f"## 用户查询\n{query}\n\n"
                f"## 可用表结构 (m_schema)\n{schema_desc}\n\n"
                f"请严格按照 m_schema 中的表名和字段名生成 SQL。\n"
                f"请按以下格式输出:\n"
                f"```sql\n你的SQL语句\n```\n\n"
                f"## 查询说明\n简要说明SQL逻辑"
            )}
        ]

        try:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS
            )
            content = response.choices[0].message.content
            return self._parse_sql_response(content)
        except Exception as e:
            return {
                "sql": "",
                "explanation": f"生成失败: {str(e)}",
                "success": False,
                "error": str(e)
            }

    def _build_schema_description(self, tables: List[Dict[str, Any]],
                                   fields: List[Dict[str, Any]]) -> str:
        desc_parts = []
        for table in tables:
            table_name = table.get("table_name", "")
            table_alias = table.get("table_alias", "")
            table_desc = table.get("description", "")
            desc_parts.append(f"### 表: {table_name} ({table_alias})\n描述: {table_desc}")

            table_fields = [
                f for f in fields
                if f.get("field_name", "").startswith(table_name + ".")
                or not any(t.get("table_name") != table_name for t in tables)
            ]
            if table_fields:
                desc_parts.append("字段:")
                for f in table_fields:
                    desc_parts.append(
                        f"  - {f.get('field_name', '')} ({f.get('field_alias', '')}): "
                        f"{f.get('data_type', 'string')} - {f.get('description', '')}"
                    )
        return "\n".join(desc_parts)

    def _parse_sql_response(self, content: str) -> Dict[str, Any]:
        sql = ""
        explanation = ""

        if "```sql" in content:
            start = content.index("```sql") + 6
            end = content.index("```", start) if "```" in content[start:] else len(content)
            sql = content[start:end].strip()
        elif "```" in content:
            start = content.index("```") + 3
            end = content.index("```", start) if "```" in content[start:] else len(content)
            sql = content[start:end].strip()

        if "查询说明" in content:
            explanation = content.split("查询说明", 1)[-1].strip()
        elif "说明" in content:
            explanation = content.split("说明", 1)[-1].strip()

        return {
            "sql": sql,
            "explanation": explanation,
            "success": bool(sql)
        }


nl2sql_agent = NL2SQLAgent()