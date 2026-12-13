---
name: data-review
description: 多维数据复盘与策略建议
category: common
version: 1.0.0
---

# 数据复盘 Skill

## 功能说明
对发布内容进行阅读量、完播率、互动率、转粉率复盘，并产出下一轮优化策略。

## 输入格式
```json
{
  "publish_data": {
    "views": 0,
    "completion_rate": 0,
    "engagement_rate": 0,
    "follow_conversion": 0
  },
  "content_meta": "内容信息",
  "historical_baseline": "历史基线"
}
```

## 输出格式
```json
{
  "review_report": "复盘报告",
  "metric_diagnosis": "指标诊断",
  "strategy_recommendations": ["策略建议"],
  "next_experiments": ["下轮实验项"]
}
```

## 处理逻辑
1. 与历史基线对比，识别拉升与下滑指标。
2. 按漏斗拆分：曝光->消费->互动->转粉。
3. 归因内容要素（选题、结构、封面、标题、节奏）。
4. 产出可执行 AB 实验建议。

## 使用示例
输入：某条内容完播率高但转粉低。
输出：建议增强结尾行动号召与人设锚点。

## 注意事项
- 策略建议必须对应具体指标问题。
- 复盘周期建议按周与月双层进行。
