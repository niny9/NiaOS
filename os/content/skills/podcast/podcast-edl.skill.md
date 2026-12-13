---
name: podcast-edl
description: 生成播客剪辑决策表
category: podcast
version: 1.0.0
---

# 播客 EDL Skill

## 功能说明
根据高光片段和完整转写稿生成 EDL（Edit Decision List）表，用于指导后期剪辑。

## 输入格式
```json
{
  "highlights": "高光片段列表",
  "transcript": "完整转写稿",
  "episode_structure": "期节目结构"
}
```

## 输出格式
```json
{
  "edl": [
    {
      "segment_id": "S1",
      "type": "intro|story|insight|cta",
      "start": "00:00:00",
      "end": "00:00:00",
      "summary": "内容摘要",
      "placement": "使用位置",
      "processing": "处理方式"
    }
  ]
}
```

## 处理逻辑
1. 合并高光与主线叙事，确定节目节奏。
2. 给每段标注类型和用途位置。
3. 指定处理动作（保留/压缩/重排/淡入淡出）。
4. 检查全片时长与信息密度平衡。

## 使用示例
输入：4 段高光 + 全量逐字稿。
输出：可直接交给剪辑师执行的 EDL 表。

## 注意事项
- 段落顺序服务叙事，不必严格按录制顺序。
- 处理方式需具体，避免“适当剪辑”类模糊表述。
