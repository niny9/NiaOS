---
name: host-material
description: 生成主持人内部资料包
category: podcast
version: 1.0.0
---

# 主持人素材库 Skill

## 功能说明
为主持人生成内部资料，包括背景资料、关键问题与追问方向，提升现场掌控力。

## 输入格式
```json
{
  "guest_profile": "嘉宾画像",
  "interview_outline": "访谈大纲",
  "recording_constraints": "录制限制"
}
```

## 输出格式
```json
{
  "background_brief": "背景资料",
  "key_questions": ["关键问题"],
  "followup_directions": ["追问方向"],
  "host_notes": "主持人提示"
}
```

## 处理逻辑
1. 汇总嘉宾背景并标注可验证事实。
2. 从大纲提取关键问题优先级。
3. 设计追问分支（深挖/澄清/反例）。
4. 输出现场应对提示（超时、跑题、敏感）。

## 使用示例
输入：大纲 v1 与嘉宾画像。
输出：一份可在录制前 30 分钟快速浏览的主持卡片。

## 注意事项
- 内部资料与嘉宾确认版口径需一致。
- 对争议信息必须标注来源等级。
