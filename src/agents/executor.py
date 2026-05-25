"""Executor Agent — 负责内容生成与多版本改写"""

from openai import OpenAI


SYSTEM_PROMPT = """你是一个内容生成执行者 (Executor Agent)。你负责：
1. 根据选题和平台要求生成高质量内容
2. 针对不同平台风格进行适配改写
3. 嵌入关键词、优化标题、添加互动引导

输出要求：
- 标题吸引人但不过度标题党
- 正文结构清晰，适合目标平台阅读习惯
- 关键词自然融入，不堆砌
- 结尾有互动引导"""


class ExecutorAgent:
    def __init__(self, client: OpenAI, model: str, temperature: float = 0.9):
        self.client = client
        self.model = model
        self.temperature = temperature

    def generate(
        self, topic: dict, platform: dict, ab_variant: str = "A"
    ) -> dict:
        platform_name = platform.get("name", "通用")
        platform_style = platform.get("style", "通用风格")
        max_length = platform.get("max_length", 2000)
        hashtag_count = platform.get("hashtag_count", 3)

        user_prompt = f"""请为「{platform_name}」平台生成一篇内容。

选题：{topic.get('title', '')}
分类：{topic.get('category', '')}
切入角度：{topic.get('angle', '')}
关键词：{', '.join(topic.get('keywords', []))}
目标受众：{topic.get('target_audience', '')}

平台风格要求：{platform_style}
字数限制：{max_length}字以内
需要 {hashtag_count} 个话题标签

A/B测试变体：{ab_variant}
- 变体A：偏理性分析风格
- 变体B：偏情感共鸣风格

请生成完整内容，包含标题、正文、标签。"""

        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=4096,
        )

        content = resp.choices[0].message.content
        return {
            "topic_id": topic.get("id", ""),
            "platform": platform_name,
            "ab_variant": ab_variant,
            "content": content,
            "word_count": len(content),
        }

    def batch_generate(
        self, topic: dict, platforms: list, ab_variants: list = ["A", "B"]
    ) -> list:
        results = []
        for platform in platforms:
            for variant in ab_variants:
                result = self.generate(topic, platform, variant)
                results.append(result)
        return results
