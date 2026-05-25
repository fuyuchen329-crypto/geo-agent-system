"""GEO 内容优化器 — 基于平台规则和反馈数据的多版本内容生成"""

from src.geo.platform_rules import get_platform, get_all_platforms


class ContentOptimizer:
    def __init__(self, executor_agent):
        self.executor = executor_agent

    def optimize_for_platforms(
        self, topic: dict, platform_names: list[str] = None
    ) -> dict[str, list]:
        """为一个选题生成多个平台的适配版本"""
        if platform_names is None:
            platforms = get_all_platforms()
        else:
            platforms = [get_platform(p) for p in platform_names]
            platforms = [p for p in platforms if p]

        results = {}
        for platform in platforms:
            versions = self.executor.batch_generate(topic, [platform], ["A", "B"])
            results[platform["name"]] = versions

        return results

    def optimize_with_feedback(
        self, topic: dict, platform_name: str, feedback_insights: dict
    ) -> dict:
        """基于历史反馈优化内容生成"""
        platform = get_platform(platform_name)
        if not platform:
            return {}

        enhanced_topic = {**topic}
        if feedback_insights.get("winning_angles"):
            enhanced_topic["angle"] = (
                f"{topic.get('angle', '')}（历史胜出角度：{feedback_insights['winning_angles']}）"
            )
        if feedback_insights.get("top_keywords"):
            enhanced_topic["keywords"] = list(
                set(topic.get("keywords", []) + feedback_insights["top_keywords"])
            )

        return self.executor.generate(enhanced_topic, platform, "optimized")
