---
name: cover-prompt
description: 生成公众号首图提示词
category: wechat
version: 1.0.0
---

# 封面 Prompt Skill

## 功能说明
根据文章主题生成可用于图片模型的公众号首图 Prompt。

## 输入格式
```json
{
  "article_theme": "文章主题",
  "visual_style": "视觉风格",
  "mood": "情绪氛围",
  "ratio": "画幅比例"
}
```

## 输出格式
```json
{
  "image_prompt": "首图生成提示词",
  "negative_prompt": "反向提示词",
  "design_notes": "设计说明"
}
```

## 处理逻辑
1. 提炼主题意象与视觉关键词。
2. 组合风格、构图、色彩、光线描述。
3. 追加负面词降低画面偏差。
4. 输出可直接复制的 Prompt 文本。

## 使用示例
输入：主题“技术乐观与现实焦虑”。
输出：一组兼具理性与情绪张力的首图提示词。

## 注意事项
- Prompt 需与文章立场一致。
- 避免过度抽象导致画面不可控。
