---
name: interview-outline
description: 生成嘉宾确认版访谈大纲
category: podcast
version: 1.0.0
---

# 访谈大纲 Skill

## 功能说明
根据嘉宾画像与节目定位生成访谈大纲 v1，同时给出亮点摘要、追问池和风险提醒。

## 输入格式
```json
{
  "guest_profile": "结构化嘉宾画像",
  "show_positioning": "节目定位",
  "episode_goal": "本期目标"
}
```

## 输出格式
```json
{
  "outline_v1": "嘉宾确认版大纲",
  "highlight_summary": "亮点摘要",
  "followup_question_pool": ["可追问问题"],
  "risk_alerts": ["风险提醒"]
}
```

## 处理逻辑
1. 先确定主线问题，后组织章节结构。
2. 每章设计主问、追问、转场问。
3. 标注高概率高光点与可控风险点。
4. 输出对外版（嘉宾确认）与对内注记。

## 使用示例
输入：创业者嘉宾画像。
输出：围绕“转折决策-方法论-复盘”三段式大纲。

## 注意事项
- 避免问题过长，保持口语可问性。
- 风险问题给出替代问法。
