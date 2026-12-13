---
name: ppt-outline
description: 将内容底稿转为 PPT 结构
category: xiaohongshu
version: 1.0.0
---

# PPT 大纲 Skill

## 功能说明
把内容底稿整理为 7-10 页的 PPT 结构，适配小红书表达节奏。

## 输入格式
```json
{
  "content_draft": "内容底稿",
  "visual_style": "视觉风格",
  "duration_target": "时长目标"
}
```

## 输出格式
```json
{
  "ppt_outline": [
    {
      "page": 1,
      "title": "页标题",
      "key_points": ["要点"],
      "visual_hint": "视觉提示"
    }
  ]
}
```

## 处理逻辑
1. 抽取主线：问题、方法、案例、结论。
2. 按“每页一个核心信息”拆分页面。
3. 为每页添加视觉与节奏提示。
4. 检查总页数与时长匹配度。

## 使用示例
输入：一篇 1500 字内容稿。
输出：9 页 PPT 大纲。

## 注意事项
- 单页信息不宜过载。
- 页间逻辑需有递进关系。
