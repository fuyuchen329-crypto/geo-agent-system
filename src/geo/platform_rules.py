"""GEO 平台规则引擎 — 不同平台的推荐机制分析与内容适配规则"""

PLATFORM_RULES = {
    "小红书": {
        "name": "小红书",
        "style": "种草笔记风，真实体验感，第一人称叙述",
        "max_length": 1000,
        "hashtag_count": 5,
        "keywords_required": True,
        "recommendation_factors": [
            "标题含关键词且控制在20字以内",
            "首图质量影响点击率权重约40%",
            "正文前3行决定用户是否展开",
            "话题标签相关性影响推荐曝光",
            "互动率（点赞/收藏/评论）是核心排序因子",
        ],
        "content_template": """【标题】{title}
{opening_hook}
{body_content}
{call_to_action}
{topic_tags}""",
    },
    "公众号": {
        "name": "公众号",
        "style": "深度图文风，信息密度高，结构清晰",
        "max_length": 3000,
        "hashtag_count": 0,
        "keywords_required": False,
        "recommendation_factors": [
            "标题决定打开率，可用疑问句或数字",
            "开头摘要决定转发率",
            "二级标题提升阅读体验",
            "文末引导关注和在看",
            "推送时间影响初始曝光（早8/中午12/晚8）",
        ],
        "content_template": """【标题】{title}
{opening_hook}
{body_content}
{call_to_action}""",
    },
    "知乎": {
        "name": "知乎",
        "style": "专业问答风，有理有据，观点明确",
        "max_length": 2000,
        "hashtag_count": 3,
        "keywords_required": True,
        "recommendation_factors": [
            "开头直接亮观点，前三句定生死",
            "引用数据或案例增加可信度",
            "分点论述提升阅读体验",
            "结尾引导赞同/收藏/评论",
            "话题标签决定初始分发范围",
        ],
        "content_template": """【回答】{title}
{opening_hook}
{body_content}
{call_to_action}
{topic_tags}""",
    },
    "抖音": {
        "name": "抖音",
        "style": "短视频脚本风，节奏密集，前3秒抓人",
        "max_length": 500,
        "hashtag_count": 5,
        "keywords_required": True,
        "recommendation_factors": [
            "前3秒完播率是最重要的推荐指标",
            "评论率和分享率权重高于点赞率",
            "音频选择影响推荐池",
            "发布时间影响冷启动流量",
            "话题标签决定内容分类和推荐路径",
        ],
        "content_template": """【口播脚本】{title}
[0-3秒] {hook}
[3-15秒] {body_content}
[15-30秒] {call_to_action}
{topic_tags}""",
    },
}


def get_platform(platform_name: str) -> dict:
    return PLATFORM_RULES.get(platform_name, {})


def get_all_platforms() -> list:
    return list(PLATFORM_RULES.values())


def get_recommendation_insights(platform_name: str) -> list:
    platform = PLATFORM_RULES.get(platform_name, {})
    return platform.get("recommendation_factors", [])
