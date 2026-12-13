---
name: topic-scoring
description: 选题价值量化评估
category: common
version: 1.0.0
---

# 选题评分 Skill

## 功能说明
对候选选题进行加权评分，判断是否值得投入制作。

## 输入格式
```json
{
  "topic_description": "选题描述",
  "hotspot_data": "热点数据",
  "account_positioning": "账号定位信息",
  "competitor_snapshot": "可选：同行覆盖情况"
}
```

## 输出格式
```json
{
  "scores": {
    "hotspot_intensity": 0,
    "painpoint_intensity": 0,
    "practicality": 0,
    "persona_fit": 0,
    "differentiation": 0
  },
  "weighted_total": 0,
  "decision": "做/观望/放弃",
  "reasoning": "评分依据"
}
```

## 处理逻辑
1. 按权重评分：热点强度20%、痛点强度20%、实操落地性25%、人设匹配度20%、差异化空间15%。
2. 计算加权总分（满分 100）。
3. 设定阈值：>=75 做，60-74 观望，<60 放弃。
4. 给出提升建议（如何补齐低分维度）。

## 使用示例
输入：某 AI 新产品发布选题。
输出：总分 78，建议做，原因是痛点强且人设匹配高。

## 注意事项
- 打分必须附依据，不能只给结论。
- 热点分高不代表必做，优先看实操落地性。
