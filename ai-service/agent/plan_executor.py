from typing import Dict, Any, List
from openai import OpenAI
from agent.system_prompt import PLAN_EXECUTOR_SYSTEM_PROMPT
from config import settings


class PlanExecutor:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL
        )
        self.max_steps = settings.PLAN_MAX_STEPS

    def generate_plan(self, query: str) -> Dict[str, Any]:
        messages = [
            {"role": "system", "content": PLAN_EXECUTOR_SYSTEM_PROMPT},
            {"role": "user", "content": f"请为以下问题生成执行计划:\n{query}"}
        ]

        try:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS
            )
            content = response.choices[0].message.content
            return self._parse_plan(content)
        except Exception as e:
            return {
                "plan": ["TABLE_RAG", "NL2SQL"],
                "reasoning": f"使用默认计划，原因: {str(e)}"
            }

    def evaluate_plan(self, query: str, current_plan: List[str],
                      step_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        messages = [
            {"role": "system", "content": PLAN_EXECUTOR_SYSTEM_PROMPT},
            {"role": "user", "content": (
                f"原始问题: {query}\n"
                f"当前计划: {current_plan}\n"
                f"已执行步骤结果: {step_results}\n\n"
                f"请评估是否需要调整后续计划，如果需要，请给出更新后的计划。"
                f"如果不需要调整，请返回原计划。"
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
            result = self._parse_plan(content)
            return {"updated_plan": result.get("plan", current_plan)}
        except Exception:
            return {"updated_plan": current_plan}

    def _parse_plan(self, content: str) -> Dict[str, Any]:
        plan = []
        reasoning = ""
        in_plan = False

        for line in content.strip().split("\n"):
            line = line.strip()
            if line.startswith("Plan:") or line.startswith("计划:"):
                in_plan = True
                continue
            if in_plan and line and any(
                keyword in line.upper()
                for keyword in ["TABLE_RAG", "NL2SQL", "ANALYSIS", "VISUALIZE"]
            ):
                step = line.split(" ", 1)[-1].strip() if " " in line else line.strip()
                for keyword in ["TABLE_RAG", "NL2SQL", "ANALYSIS", "VISUALIZE"]:
                    if keyword in step.upper():
                        plan.append(keyword)
                        break
            if "Reasoning" in line or "推理" in line:
                reasoning = line.split(":", 1)[-1].strip() if ":" in line else ""

        if not plan:
            plan = ["TABLE_RAG", "NL2SQL"]

        return {"plan": plan, "reasoning": reasoning}


plan_executor = PlanExecutor()