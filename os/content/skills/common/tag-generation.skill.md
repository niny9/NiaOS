---
name: tag-generation
description: 生成分层标签组合
category: common
version: 1.0.0
---

# 标签生成 Skill

## 功能说明
根据内容核心与平台特性生成 8-12 个分层标签，覆盖核心词、长尾词、定位词、热点词。

## 输入格式
```json
{
  "content_core": "内容核心",
  "platform_type": "平台类型",
  "audience_profile": "受众画像",
  "hotspot_terms": "可选热点词"
}
```

## 输出格式
```json
{
  "core_tags": [""],
  "long_tail_tags": [""],
  "positioning_tags": [""],
  "hotspot_tags": [""],
  "final_tag_set": ["8-12 个标签"]
}
```

## 处理逻辑
1. 提炼主题主词和语义近邻词。
2. 按平台搜索习惯生成长尾检索词。
3. 叠加账号定位词，保持人设一致性。
4. 融合热点词并控制标签总量与重复度。

## 使用示例
输入：AI 提效内容（小红书）。
输出：兼顾搜索流量与定位沉淀的 10 个标签组合。

## 注意事项
- 避免纯大词堆叠，必须有可检索长尾词。
- 热点词占比不宜超过总标签数的 30%。
