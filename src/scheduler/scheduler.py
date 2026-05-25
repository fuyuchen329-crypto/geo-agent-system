"""定时任务调度器 — 驱动整个 Pipeline 持续运行"""

import json
import os
import time
from datetime import datetime
from threading import Thread


class TaskScheduler:
    def __init__(
        self,
        planner,
        optimizer,
        ab_engine,
        metrics_collector,
        prompt_evolution,
        config: dict,
        output_dir: str = "./output",
    ):
        self.planner = planner
        self.optimizer = optimizer
        self.ab_engine = ab_engine
        self.metrics_collector = metrics_collector
        self.prompt_evolution = prompt_evolution
        self.config = config
        self.output_dir = output_dir
        self.running = False
        self.cycle_count = 0

        os.makedirs(output_dir, exist_ok=True)

    def run_cycle(self, domain: str = "科技与AI"):
        """执行一个完整的内容生产周期"""
        print(f"\n{'='*60}")
        print(f"[Cycle {self.cycle_count + 1}] 开始 — {datetime.now().isoformat()}")
        print(f"{'='*60}")

        # Phase 1: Planner 选题规划
        print("\n[Phase 1] Planner — 选题规划...")
        plan = self.planner.plan(domain)
        topics = plan.get("topics", [])
        print(f"  生成 {len(topics)} 个选题")

        if not topics:
            print("  无选题，跳过本次循环")
            return

        # Phase 2: Executor + Optimizer 多平台生成
        print(f"\n[Phase 2] Executor + Optimizer — 多平台内容生成...")
        all_content = []
        for topic in topics[: self.config.get("scheduler", {}).get("topics_per_cycle", 3)]:
            platform_results = self.optimizer.optimize_for_platforms(topic)
            for platform_name, versions in platform_results.items():
                all_content.extend(versions)
                print(f"  生成: {topic['title'][:30]} → {platform_name} ({len(versions)}版本)")

        # Phase 3: Reviewer + A/B Test
        print(f"\n[Phase 3] Reviewer — 质量评估与A/B测试...")
        ab_results = []
        for i in range(0, len(all_content), 2):
            if i + 1 < len(all_content):
                a, b = all_content[i], all_content[i + 1]
                platform = {"name": a.get("platform", ""), "style": ""}
                result = self.ab_engine.run_test(a, b, platform)
                ab_results.append(result)
                print(f"  A/B测试: {a['platform']} — 胜出变体 {result['winner']} (delta={result['score_delta']})")

        # Phase 4: Metrics 指标采集
        print(f"\n[Phase 4] Metrics — 指标数据采集...")
        metrics_data = []
        for item in all_content:
            metrics = self.metrics_collector.collect(item, item.get("platform", ""))
            metrics_data.append(metrics)
        print(f"  采集 {len(metrics_data)} 条指标数据")

        # Phase 5: Prompt Evolution 策略进化
        print(f"\n[Phase 5] Evolution — Prompt策略进化...")
        evolution = self.prompt_evolution.analyze_winners(ab_results, metrics_data)
        print(f"  进化方向: {self.prompt_evolution._synthesize_direction([evolution])}")

        # Save cycle report
        report = {
            "cycle": self.cycle_count + 1,
            "timestamp": datetime.now().isoformat(),
            "domain": domain,
            "plan": plan,
            "content_count": len(all_content),
            "ab_results": {
                "total_tests": len(ab_results),
                "winners": [r["winner"] for r in ab_results],
            },
            "evolution": evolution,
        }

        report_file = os.path.join(
            self.output_dir, f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        self.cycle_count += 1
        print(f"\n报告已保存: {report_file}")
        print(f"[Cycle {self.cycle_count}] 完成")
        return report

    def start(self, domain: str = "科技与AI", interval_minutes: int = 60):
        """启动定时任务"""
        interval_minutes = interval_minutes or self.config.get("scheduler", {}).get("interval_minutes", 60)
        self.running = True

        print(f"调度器已启动 — 每 {interval_minutes} 分钟执行一次")

        def loop():
            while self.running:
                try:
                    self.run_cycle(domain)
                except Exception as e:
                    print(f"[Error] 循环异常: {e}")

                for _ in range(interval_minutes * 60):
                    if not self.running:
                        break
                    time.sleep(1)

        thread = Thread(target=loop, daemon=True)
        thread.start()
        return thread

    def stop(self):
        self.running = False
