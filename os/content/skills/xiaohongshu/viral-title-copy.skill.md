---
name: viral-title-copy
description: 生成爆款标题与正文文案
category: xiaohongshu
version: 1.0.0
---

# 爆款标题文案 Skill

## 功能说明
生成约 20 字标题与约 500 字正文文案，并附标签建议。

## 输入格式
```json
{
  "content_core": "内容核心",
  "xiaohongshu_methodology": "小红书方法论",
  "target_audience": "目标人群"
}
```

## 输出格式
```json
{
  "title": "20字左右标题",
  "body_copy": "500字左右文案",
  "tag_suggestions": ["标签建议"]
}
```

## 处理逻辑
1. 先提炼冲突与收益点，生成标题钩子。
2. 文案采用“痛点-方法-案例-行动”结构。
3. 控制密度与可读性平衡。
4. 生成与主题匹配的标签组合。

## 使用示例
输入：职场 AI 提效方法。
输出：1 个标题、1 篇正文、10 个标签建议。

## 注意事项
- 标题需真实可兑现，避免标题党。
- 文案不应堆砌术语。
