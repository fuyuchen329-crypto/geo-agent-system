"""GEO Multi-Agent Content System — 主入口"""

import os
import sys
import yaml
import argparse
from openai import OpenAI

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.planner import PlannerAgent
from src.agents.executor import ExecutorAgent
from src.agents.reviewer import ReviewerAgent
from src.geo.optimizer import ContentOptimizer
from src.geo.ab_test import ABTestEngine
from src.feedback.metrics import MetricsCollector
from src.feedback.prompt_evo import PromptEvolution
from src.scheduler.scheduler import TaskScheduler


def load_config(config_path: str) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        raw = f.read()
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    raw = raw.replace("${DEEPSEEK_API_KEY}", api_key)
    return yaml.safe_load(raw)


def create_client(config: dict) -> OpenAI:
    return OpenAI(
        api_key=os.environ.get("DEEPSEEK_API_KEY", ""),
        base_url=config.get("llm", {}).get("base_url", "https://api.deepseek.com/v1"),
    )


def main():
    parser = argparse.ArgumentParser(description="GEO Multi-Agent Content System")
    parser.add_argument("--config", default="config.yaml", help="配置文件路径")
    parser.add_argument("--domain", default="科技与AI", help="内容领域")
    parser.add_argument("--mode", choices=["once", "serve"], default="once", help="运行模式")
    parser.add_argument("--interval", type=int, default=60, help="定时运行间隔（分钟）")
    args = parser.parse_args()

    config = load_config(args.config)
    client = create_client(config)

    llm_config = config.get("llm", {})
    model = llm_config.get("model", "deepseek-chat")
    agent_config = config.get("agents", {})

    planner = PlannerAgent(client, model, agent_config.get("planner", {}).get("temperature", 0.7))
    executor = ExecutorAgent(client, model, agent_config.get("executor", {}).get("temperature", 0.9))
    reviewer = ReviewerAgent(client, model, agent_config.get("reviewer", {}).get("temperature", 0.3))

    optimizer = ContentOptimizer(executor)
    ab_engine = ABTestEngine(reviewer)
    metrics = MetricsCollector()
    prompt_evo = PromptEvolution()

    scheduler = TaskScheduler(
        planner=planner,
        optimizer=optimizer,
        ab_engine=ab_engine,
        metrics_collector=metrics,
        prompt_evolution=prompt_evo,
        config=config,
    )

    if args.mode == "serve":
        print(f"启动持续运行模式，领域：{args.domain}，间隔：{args.interval}分钟")
        thread = scheduler.start(args.domain, args.interval)
        print("按 Ctrl+C 停止...")
        try:
            while thread.is_alive():
                thread.join(timeout=1)
        except KeyboardInterrupt:
            scheduler.stop()
            print("\n调度器已停止")
    else:
        report = scheduler.run_cycle(args.domain)
        print("\n" + "=" * 60)
        print("报告摘要:")
        print(f"  选题数: {len(report['plan'].get('topics', []))}")
        print(f"  内容数: {report['content_count']}")
        print(f"  A/B测试数: {report['ab_results']['total_tests']}")
        print("=" * 60)


if __name__ == "__main__":
    main()
