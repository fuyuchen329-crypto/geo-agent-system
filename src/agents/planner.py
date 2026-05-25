"""Planner Agent — 内容选题与策略规划"""

import json
from openai import OpenAI


SYSTEM_PROMPT = """你是一个内容策略规划师 (Planner Agent)。你负责：
1. 分析目标受众和平台特性，拆解内容选题
2. 为每个选题制定内容策略和关键词方案
3. 规划多平台分发顺序和版本差异

输出格式（JSON）：
{
  "topics": [
    {
      "id": "topic_001",
      "title": "选题标题",
      "category": "分类",
      "target_audience": "目标受众",
      "keywords": ["关键词1", "关键词2"],
      "angle": "切入角度",
      "platforms": ["小红书", "知乎"],
      "priority": 1-5,
      "reason": "选题理由"
    }
  ],
  "strategy_notes": "整体策略说明"
}"""


class PlannerAgent:
    def __init__(self, client: OpenAI, model: str, temperature: float = 0.7):
        self.client = client
        self.model = model
        self.temperature = temperature

    def plan(self, domain: str, goal: str = "提升内容曝光和用户互动") -> dict:
        user_prompt = f"领域：{domain}\n目标：{goal}\n请规划3-5个内容选题。"

        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=4096,
        )

        raw = resp.choices[0].message.content
        return self._parse(raw)

    def _parse(self, raw: str) -> dict:
        raw = raw.strip()
        if raw.startswith("```"):
            lines = raw.split("\n")
            raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"topics": [], "strategy_notes": raw, "parse_error": True}
