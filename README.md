# GEO Multi-Agent Content System

基于多 Agent 协同的 GEO 内容生成与优化系统，通过「选题规划 → 多平台生成 → 质量评估 → A/B 测试 → 策略进化」的闭环工作流，实现内容的自动化生产与持续优化。

## 架构

```
Planner Agent (选题规划)
     ↓
Executor Agent (内容生成)  →  Content Optimizer (多平台适配)
     ↓                          ↕
Reviewer Agent (质量评估)  →  A/B Test Engine (变体对比)
     ↓                          ↕
Metrics Collector (数据采集) →  Prompt Evolution (策略进化)
     ↓
  下一轮循环 (更好的 Prompt, 更好的选题)
```

## 多 Agent 协同

- **Planner Agent**：选题规划与策略拆解，根据领域和目标受众生成内容选题
- **Executor Agent**：内容生成与执行，支持多平台风格适配（小红书/公众号/知乎/抖音）
- **Reviewer Agent**：质量评估与策略修正，六维度评分（标题/关键词/平台适配/可读性/互动/原创性）

## GEO 优化引擎

- 内建小红书、公众号、知乎、抖音推荐机制分析
- A/B 测试策略引擎：自动对比理性/情感两种变体
- Prompt 进化：基于历史胜出数据反向优化生成策略
- 多版本内容分发：同一选题自动生成多个平台适配版本

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 配置 API Key
export DEEPSEEK_API_KEY="your-key"

# 单次运行
python -m src.main --domain "人工智能" --mode once

# 持续运行（每60分钟一个循环）
python -m src.main --domain "科技与AI" --mode serve --interval 60
```

## 项目结构

```
geo-agent-system/
├── src/
│   ├── agents/          # 多 Agent 协同层
│   │   ├── planner.py   # 选题策略规划
│   │   ├── executor.py  # 内容生成执行
│   │   └── reviewer.py  # 质量评估审核
│   ├── geo/             # GEO 优化引擎
│   │   ├── platform_rules.py  # 平台规则库
│   │   ├── optimizer.py       # 多平台优化器
│   │   └── ab_test.py         # A/B测试引擎
│   ├── scheduler/       # 定时调度
│   │   └── scheduler.py
│   └── feedback/        # 反馈与进化
│       ├── metrics.py   # 数据采集
│       └── prompt_evo.py # Prompt进化
├── data/                # 运行数据存储
├── output/              # 报告输出
├── config.yaml          # 配置文件
└── requirements.txt
```

## Token 消耗估算

单个完整周期（3个选题 × 4个平台 × 2个变体）：
- Planner: ~2K tokens
- Executor: ~24K tokens（每篇约1K tokens输入输出）
- Reviewer: ~48K tokens（每篇评审约2K tokens）
- 总计：约 74K tokens/周期

## License

MIT
