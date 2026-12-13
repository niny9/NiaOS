---
name: highlight-detection
description: 从逐字稿识别高光片段
category: podcast
version: 1.0.0
---

# 高光识别 Skill

## 功能说明
从含时间戳的逐字稿中识别 3-4 个高光片段，输出完整对话段而非碎片句。

## 输入格式
```json
{
  "transcript_with_timestamps": "逐字稿+时间戳",
  "episode_goal": "节目目标",
  "highlight_rules": "高光判定规则"
}
```

## 输出格式
```json
{
  "highlights": [
    {
      "segment_id": "H1",
      "start": "00:00:00",
      "end": "00:00:00",
      "full_dialogue": "完整对话",
      "reason": "高光理由"
    }
  ]
}
```

## 处理逻辑
1. 按语义连续性切分对话片段。
2. 依据情绪峰值、信息密度、反差感评分。
3. 过滤上下文不足的碎片句。
4. 输出 3-4 段可独立传播的完整片段。

## 使用示例
输入：60 分钟访谈逐字稿。
输出：4 段含完整上下文的高光对话。

## 注意事项
- 片段必须可单独理解。
- 起止时间要对齐转写时间码。
