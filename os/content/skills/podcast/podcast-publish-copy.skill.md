---
name: podcast-publish-copy
description: 生成播客发布文案包
category: podcast
version: 1.0.0
---

# 播客发布文案 Skill

## 功能说明
基于访谈内容与高光片段生成小宇宙简介、标题与 shownotes 的完整发布文案包。

## 输入格式
```json
{
  "interview_content": "访谈内容摘要",
  "highlights": "高光片段",
  "platform_rules": "平台规则",
  "tone": "文案语气"
}
```

## 输出格式
```json
{
  "title_options": ["标题"],
  "episode_intro": "小宇宙简介",
  "shownotes": "shownotes 正文",
  "cta": "行动引导"
}
```

## 处理逻辑
1. 提炼本期核心冲突与关键收获。
2. 生成多组标题并控制平台风格。
3. 按时间线组织 shownotes，嵌入高光信息。
4. 输出转发友好的收尾引导语。

## 使用示例
输入：一期创业者访谈摘要。
输出：3 个标题 + 完整简介 + 分段 shownotes。

## 注意事项
- 标题避免过度夸张与误导。
- shownotes 时间点应与音频内容一致。
