from typing import Dict, Any, List
from agent.react_agent import react_agent
from agent.plan_executor import plan_executor
from config import settings


class AgentManager:
    def __init__(self):
        self.react_agent = react_agent
        self.plan_executor = plan_executor

    def think(self, query: str, history: List[Dict[str, Any]], mode: str = "react") -> Dict[str, Any]:
        if mode == "plan_executor":
            plan_result = self.plan_executor.generate_plan(query)
            return {
                "thought": f"生成执行计划: {plan_result.get('plan', [])}",
                "action": plan_result.get("plan", ["TABLE_RAG"])[0] if plan_result.get("plan") else "FINISH",
                "plan": plan_result.get("plan", []),
                "reasoning": plan_result.get("reasoning", "")
            }
        return self.react_agent.think(query, history)

    def generate_plan(self, query: str) -> Dict[str, Any]:
        return self.plan_executor.generate_plan(query)

    def evaluate_plan(self, query: str, current_plan: List[str],
                      step_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        return self.plan_executor.evaluate_plan(query, current_plan, step_results)

    def get_available_modes(self) -> List[Dict[str, Any]]:
        return [
            {
                "mode": "react",
                "name": "ReAct 模式",
                "description": "think/act 循环，逐步推理执行，适合复杂多步骤问题",
                "max_iterations": settings.REACT_MAX_ITERATIONS
            },
            {
                "mode": "plan_executor",
                "name": "Plan&Executor 模式",
                "description": "先生成计划再逐步执行，支持动态更新，适合结构化任务",
                "max_steps": settings.PLAN_MAX_STEPS
            }
        ]


agent_manager = AgentManager()