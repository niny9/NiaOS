---
name: narration-script
description: 按 PPT 页生成口播稿
category: xiaohongshu
version: 1.0.0
---

# 口播稿 Skill

## 功能说明
基于 PPT 大纲生成按页对应的口播稿，控制在 5 分钟内。

## 输入格式
```json
{
  "ppt_outline": "PPT 大纲",
  "speaking_style": "口播风格",
  "time_limit_minutes": 5
}
```

## 输出格式
```json
{
  "page_scripts": [
    {
      "page": 1,
      "script": "该页口播内容",
      "estimated_seconds": 0
    }
  ],
  "total_estimated_seconds": 0
}
```

## 处理逻辑
1. 按页生成开场句、解释句、收束句。
2. 控制语速对应时长预算。
3. 保持页间转场自然。
4. 输出总时长估算并标注超时页。

## 使用示例
输入：8 页 PPT 大纲。
输出：8 段口播，总时长约 290 秒。

## 注意事项
- 口播应口语化，避免书面堆砌。
- 超过 5 分钟时优先删例子而非删结论。
