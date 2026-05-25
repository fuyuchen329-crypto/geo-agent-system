"""Prompt 进化引擎 — 基于反馈数据反向优化生成策略"""

import json
import os
from datetime import datetime


class PromptEvolution:
    """基于A/B测试结果和指标数据，自动迭代优化Prompt策略"""

    def __init__(self, data_dir: str = "./data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.evolution_file = os.path.join(data_dir, "prompt_evolution.json")

    def analyze_winners(self, ab_test_results: list, metrics_data: list) -> dict:
        """分析胜出版本的共性特征，提炼优化方向"""
        insights = {
            "timestamp": datetime.now().isoformat(),
            "winning_angles": [],
            "winning_styles": [],
            "top_keywords": [],
            "optimal_length_range": [],
            "platform_tips": {},
        }

        # 从A/B测试中提取胜出版本的共性
        winners = [r for r in ab_test_results if r.get("winner")]
        for w in winners:
            if w.get("winning_reasons"):
                for reason in w["winning_reasons"]:
                    if "角度" in reason or "切入" in reason:
                        insights["winning_angles"].append(reason)
                    if "风格" in reason or "文风" in reason:
                        insights["winning_styles"].append(reason)

        # 从指标数据中提取高效内容特征
        sorted_by_engagement = sorted(
            metrics_data,
            key=lambda x: x.get("engagement_rate", 0),
            reverse=True,
        )
        for item in sorted_by_engagement[:3]:
            platform = item.get("platform", "")
            if platform not in insights["platform_tips"]:
                insights["platform_tips"][platform] = {
                    "best_variant": item.get("ab_variant", ""),
                    "sample_ctr": item.get("ctr", 0),
                }

        insights["winning_angles"] = list(set(insights["winning_angles"]))[:5]
        insights["winning_styles"] = list(set(insights["winning_styles"]))[:5]

        self._save(insights)
        return insights

    def get_evolution_plan(self) -> dict:
        """获取Prompt进化计划"""
        history = self._load_history()
        if not history:
            return {"generation": 0, "prompts": {}, "message": "暂无进化数据"}

        generation = len(history)
        latest = history[-1]

        return {
            "generation": generation,
            "latest_insights": latest,
            "evolution_direction": self._synthesize_direction(history),
        }

    def _synthesize_direction(self, history: list) -> str:
        """从历史洞察中综合进化方向"""
        all_angles = []
        for h in history:
            all_angles.extend(h.get("winning_angles", []))

        if not all_angles:
            return "继续积累数据"

        angle_counts = {}
        for angle in all_angles:
            angle_counts[angle] = angle_counts.get(angle, 0) + 1

        top = sorted(angle_counts, key=angle_counts.get, reverse=True)[:3]
        return f"优先采用以下角度：{'；'.join(top)}"

    def _save(self, insights: dict):
        history = self._load_history()
        history.append(insights)
        with open(self.evolution_file, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

    def _load_history(self) -> list:
        if not os.path.exists(self.evolution_file):
            return []
        try:
            with open(self.evolution_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
