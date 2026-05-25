"""A/B 测试策略引擎 — 多版本内容对比与胜出策略分析"""

import json
import os
from datetime import datetime


class ABTestEngine:
    def __init__(self, reviewer_agent, data_dir: str = "./data"):
        self.reviewer = reviewer_agent
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.results_file = os.path.join(data_dir, "ab_test_results.json")

    def run_test(self, variant_a: dict, variant_b: dict, platform: dict) -> dict:
        """运行一次A/B测试"""
        comparison = self.reviewer.compare_ab(variant_a, variant_b, platform)

        result = {
            "timestamp": datetime.now().isoformat(),
            "platform": platform.get("name", ""),
            "topic_id": variant_a.get("topic_id", ""),
            "winner": comparison["winner"],
            "score_delta": comparison["score_delta"],
            "variant_a_score": comparison["variant_a"].get("overall_score", 0),
            "variant_b_score": comparison["variant_b"].get("overall_score", 0),
            "winning_reasons": comparison[comparison["winner"]].get("suggestions", []),
        }

        self._save_result(result)
        return result

    def batch_test(self, content_batch: list, platform: dict) -> list:
        """批量A/B测试"""
        results = []
        for i in range(0, len(content_batch), 2):
            if i + 1 < len(content_batch):
                a = content_batch[i]
                b = content_batch[i + 1]
                result = self.run_test(a, b, platform)
                results.append(result)
        return results

    def get_insights(self, platform_name: str = None, days: int = 7) -> dict:
        """获取A/B测试的统计洞察"""
        history = self._load_history()

        if platform_name:
            history = [h for h in history if h.get("platform") == platform_name]

        if not history:
            return {"total_tests": 0, "message": "暂无测试数据"}

        a_wins = sum(1 for h in history if h["winner"] == "A")
        b_wins = sum(1 for h in history if h["winner"] == "B")

        return {
            "total_tests": len(history),
            "variant_a_win_rate": round(a_wins / len(history), 2),
            "variant_b_win_rate": round(b_wins / len(history), 2),
            "avg_score_delta": round(
                sum(h["score_delta"] for h in history) / len(history), 2
            ),
            "recent_winners": history[-5:],
        }

    def _save_result(self, result: dict):
        history = self._load_history()
        history.append(result)
        with open(self.results_file, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

    def _load_history(self) -> list:
        if not os.path.exists(self.results_file):
            return []
        try:
            with open(self.results_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
