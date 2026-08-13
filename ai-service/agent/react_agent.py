from typing import Dict, Any, List
from openai import OpenAI
from agent.system_prompt import REACT_SYSTEM_PROMPT
from config import settings


class ReActAgent:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL
        )
        self.max_iterations = settings.REACT_MAX_ITERATIONS

    def think(self, query: str, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        messages = [
            {"role": "system", "content": REACT_SYSTEM_PROMPT},
            {"role": "user", "content": f"用户问题: {query}\n\n历史步骤:\n{self._format_history(history)}"}
        ]

        try:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS
            )
            content = response.choices[0].message.content
            return self._parse_think(content)
        except Exception as e:
            return {
                "thought": f"思考过程出错: {str(e)}",
                "action": "FINISH",
                "answer": "抱歉，处理过程中出现错误，请稍后重试。"
            }

    def _parse_think(self, content: str) -> Dict[str, Any]:
        result = {"thought": "", "action": "FINISH", "answer": ""}
        lines = content.strip().split("\n")
        for line in lines:
            line = line.strip()
            if line.startswith("Thought:") or line.startswith("思考:"):
                result["thought"] = line.split(":", 1)[1].strip()
            elif line.startswith("Action:") or line.startswith("操作:"):
                action = line.split(":", 1)[1].strip()
                result["action"] = action
            elif line.startswith("Answer:") or line.startswith("回答:"):
                result["answer"] = line.split(":", 1)[1].strip()

        if not result["thought"]:
            result["thought"] = "分析用户问题"
        return result

    def _format_history(self, history: List[Dict[str, Any]]) -> str:
        if not history:
            return "无"
        formatted = []
        for h in history:
            formatted.append(
                f"步骤{h.get('step', '?')}: "
                f"思考={h.get('thought', '')}, "
                f"操作={h.get('action', '')}, "
                f"观察={h.get('observation', {})}"
            )
        return "\n".join(formatted)


react_agent = ReActAgent()