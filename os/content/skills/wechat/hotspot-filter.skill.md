---
name: hotspot-filter
description: 筛选公众号可写热点
category: wechat
version: 2.0.0
---

# 公众号热点筛选 Skill

## 功能说明
判断热点是否适合公众号写作，重点评估其是否位于人文与科技交叉口。提供详细的评估依据、数据支持和风险分析。

## 输入格式
```json
{
  “hotspot_candidates”: [
    {
      “id”: “hotspot_1”,
      “event”: “热点事件描述”,
      “source”: “来源（AI新闻/科技政策/社会信号）”
    },
    {
      “id”: “hotspot_2”,
      “event”: “另一个热点事件”,
      “source”: “来源”
    }
  ],
  “account_positioning”: “账号定位”,
  “audience_interest”: “受众兴趣”,
  “desired_count”: 3
}
```

## 输出格式
```json
{
  “top_hotspots”: [
    {
      “id”: “hotspot_2”,
      “rank”: 1,
      “writability”: “可写”,
      “writability_score”: 87,
      “core_question”: “核心问题”,
      “writing_angles”: [
        {
          “angle”: “写作角度”,
          “depth_potential”: “深度潜力说明”,
          “differentiation”: “与常规报道的差异点”
        }
      ],
      “evaluation_details”: {
        “humanistic_tech_intersection”: {
          “score”: 90,
          “reasoning”: “为什么这个热点位于人文科技交叉口”,
          “evidence”: “具体的人文议题和技术要素”
        },
        “audience_match”: {
          “score”: 85,
          “reasoning”: “为什么受众会关心这个话题”,
          “pain_points”: [“受众痛点1”, “受众痛点2”]
        },
        “content_sustainability”: {
          “score”: 80,
          “reasoning”: “这个话题的长期价值”,
          “shelf_life”: “预计讨论周期”
        },
        “execution_feasibility”: {
          “score”: 75,
          “reasoning”: “写作难度和资源需求”,
          “required_resources”: [“需要的素材或专业知识”]
        }
      },
      “competitor_analysis”: {
        “similar_coverage”: “其他账号是否已覆盖”,
        “differentiation_opportunity”: “我们的差异化机会”
      },
      “risk_assessment”: {
        “risks”: [“风险点1”, “风险点2”],
        “mitigation”: “规避建议”
      },
      “data_support”: {
        “search_trends”: “相关搜索趋势（如有）”,
        “social_signals”: “社交媒体讨论热度”,
        “reference_cases”: “类似话题的历史数据”
      }
    }
  ],
  “rejected_hotspots”: [
    {
      “id”: “hotspot_5”,
      “event”: “被拒绝的热点”,
      “rejection_reason”: “为什么不适合写”,
      “score”: 45
    }
  ],
  “recommendation”: “建议选择 hotspot_2，因为...”
}
```

## 处理逻辑

### 1. 多维度评分（0-100分）
- **人文科技交叉度**（权重 30%）：是否同时涉及技术变革和人的处境
- **受众匹配度**（权重 25%）：是否击中目标受众的关注点和痛点
- **内容可持续性**（权重 25%）：是否有长期讨论价值，而非纯时效性新闻
- **执行可行性**（权重 20%）：写作难度、素材可得性、专业门槛

### 2. 核心问题提取
- 必须是**开放性问题**，而非事实陈述
- 必须触及**长期议题**，而非短期事件
- 必须与**人的处境**相关，而非纯技术参数

### 3. 写作角度设计
- 每个角度必须说明**深度潜力**（能挖多深）
- 每个角度必须说明**差异化**（与常规报道的区别）
- 优先选择**反常识**或**被忽视**的角度

### 4. 竞品分析
- 检查同类账号是否已覆盖
- 识别差异化机会
- 评估我们的独特视角

### 5. 风险识别
- 政策敏感性
- 事实争议性
- 观点极化风险
- 时效性过强（可能很快过时）

### 6. 数据支持
- 搜索趋势（如 Google Trends、微信指数）
- 社交媒体讨论热度
- 类似话题的历史表现数据

## 使用示例

**输入**：
```json
{
  “hotspot_event”: “OpenAI 发布 GPT-5，多模态能力大幅提升”,
  “account_positioning”: “人文视角的科技观察”,
  “audience_interest”: “关注 AI 发展的知识工作者”
}
```

**输出**：
```json
{
  “writability”: “可写”,
  “writability_score”: 85,
  “evaluation_details”: {
    “humanistic_tech_intersection”: {
      “score”: 90,
      “reasoning”: “GPT-5 的多模态能力提升直接触及知识工作的边界重构问题”,
      “evidence”: “技术要素：多模态整合、能力边界扩展；人文议题：工作意义、认知焦虑、人机关系”
    },
    “audience_match”: {
      “score”: 85,
      “reasoning”: “知识工作者正面临 AI 能力提升带来的职业焦虑和身份认同危机”,
      “pain_points”: [“担心被 AI 替代”, “不确定如何与 AI 协作”, “质疑自身价值”]
    }
  },
  “data_support”: {
    “reference_cases”: “GPT-4 发布时，相关深度文章平均阅读量 5-10万，互动率 8-12%”
  }
}
```

## 注意事项
- **必须提供具体依据**，不能只给结论
- **必须量化评估**，用分数体现判断标准
- **必须引用数据**，即使是估算也要说明来源
- **必须识别风险**，不能只看机会
- 不追纯流量热点，优先可沉淀观点的选题
- 角度需与账号长期定位一致
