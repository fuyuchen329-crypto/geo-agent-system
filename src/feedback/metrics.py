"""反馈数据采集 — 模拟曝光/点击/转化数据的收集与分析"""

import json
import os
import random
from datetime import datetime, timedelta


class MetricsCollector:
    """模拟数据采集器，实际使用时可替换为真实API调用"""

    def __init__(self, data_dir: str = "./data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.metrics_file = os.path.join(data_dir, "content_metrics.json")

    def collect(self, content_item: dict, platform: str) -> dict:
        """为一条内容生成模拟指标"""
        quality = random.uniform(0.5, 1.0)
        metrics = {
            "content_id": content_item.get("topic_id", ""),
            "platform": platform,
            "ab_variant": content_item.get("ab_variant", ""),
            "timestamp": datetime.now().isoformat(),
            "impressions": int(random.randint(100, 10000) * quality),
            "clicks": int(random.randint(10, 1000) * quality),
            "likes": int(random.randint(1, 200) * quality),
            "comments": int(random.randint(0, 50) * quality),
            "shares": int(random.randint(0, 30) * quality),
            "ctr": round(random.uniform(0.01, 0.15) * quality, 4),
            "engagement_rate": round(random.uniform(0.005, 0.08) * quality, 4),
        }
        metrics["conversion_rate"] = round(metrics["engagement_rate"] * random.uniform(0.1, 0.5), 4)

        self._save(metrics)
        return metrics

    def get_platform_stats(self, platform: str, days: int = 7) -> dict:
        """获取平台级别的统计数据"""
        history = self._load_history()
        cutoff = datetime.now() - timedelta(days=days)

        platform_data = [
            h for h in history
            if h.get("platform") == platform
            and datetime.fromisoformat(h["timestamp"]) > cutoff
        ]

        if not platform_data:
            return {"platform": platform, "total_items": 0, "message": "暂无数据"}

        return {
            "platform": platform,
            "total_items": len(platform_data),
            "total_impressions": sum(h["impressions"] for h in platform_data),
            "total_clicks": sum(h["clicks"] for h in platform_data),
            "avg_ctr": round(sum(h["ctr"] for h in platform_data) / len(platform_data), 4),
            "avg_engagement": round(
                sum(h["engagement_rate"] for h in platform_data) / len(platform_data), 4
            ),
            "top_content_ids": sorted(
                platform_data, key=lambda x: x["engagement_rate"], reverse=True
            )[:3],
        }

    def get_ab_comparison(self, content_id: str) -> dict:
        """对比同一内容A/B变体的表现"""
        history = self._load_history()
        variants = [h for h in history if h.get("content_id") == content_id]

        result = {}
        for v in variants:
            variant_key = v.get("ab_variant", "unknown")
            if variant_key not in result:
                result[variant_key] = {
                    "impressions": 0, "clicks": 0, "engagement_rate": 0, "count": 0,
                }
            result[variant_key]["impressions"] += v["impressions"]
            result[variant_key]["clicks"] += v["clicks"]
            result[variant_key]["engagement_rate"] += v["engagement_rate"]
            result[variant_key]["count"] += 1

        for key in result:
            result[key]["avg_engagement"] = round(
                result[key]["engagement_rate"] / result[key]["count"], 4
            )

        return result

    def _save(self, metrics: dict):
        history = self._load_history()
        history.append(metrics)
        with open(self.metrics_file, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

    def _load_history(self) -> list:
        if not os.path.exists(self.metrics_file):
            return []
        try:
            with open(self.metrics_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
