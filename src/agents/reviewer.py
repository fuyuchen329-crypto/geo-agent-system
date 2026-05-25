"""Reviewer Agent — 质量评估与策略修正"""

import json
from openai import OpenAI


SYSTEM_PROMPT = """你是一个内容质量审核员 (Reviewer Agent)。你负责：
1. 评估生成内容的质量：可读性、SEO友好度、平台适配度
2. 对比A/B变体，选出更优版本
3. 给出具体的修改建议和策略修正意见

评分维度（每项1-10分）：
- 标题吸引力：是否抓人眼球
- 关键词布局：是否自然融入
- 平台适配：是否符合该平台的内容风格
- 可读性：是否易于阅读和理解
- 互动引导：是否有有效的互动设计
- 原创性：内容是否有独特观点

输出格式（JSON）：
{
  "overall_score": 7.5,
  "dimensions": {
    "title_appeal": 8,
    "keywords": 7,
    "platform_fit": 8,
    "readability": 7,
    "engagement": 6,
    "originality": 8
  },
  "ab_winner": "A",
  "issues": ["问题描述"],
  "suggestions": ["改进建议"],
  "revised_prompt_hint": "下次生成的Prompt优化方向"
}"""


class ReviewerAgent:
    def __init__(self, client: OpenAI, model: str, temperature: float = 0.3):
        self.client = client
        self.model = model
        self.temperature = temperature

    def review(self, content_item: dict, platform: dict) -> dict:
        user_prompt = f"""请评审以下为「{platform.get('name', '')}」平台生成的内容。

平台风格要求：{platform.get('style', '')}

A/B变体：{content_item.get('ab_variant', '')}

内容：
{content_item.get('content', '')}
---

请给出评分和建议。"""

        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=2048,
        )

        raw = resp.choices[0].message.content
        return self._parse(raw)

    def compare_ab(self, variant_a: dict, variant_b: dict, platform: dict) -> dict:
        a_review = self.review(variant_a, platform)
        b_review = self.review(variant_b, platform)

        score_a = a_review.get("overall_score", 0)
        score_b = b_review.get("overall_score", 0)

        return {
            "variant_a": a_review,
            "variant_b": b_review,
            "winner": "A" if score_a >= score_b else "B",
            "score_delta": abs(score_a - score_b),
        }

    def _parse(self, raw: str) -> dict:
        raw = raw.strip()
        if raw.startswith("```"):
            lines = raw.split("\n")
            raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"overall_score": 0, "dimensions": {}, "issues": [raw], "parse_error": True}
