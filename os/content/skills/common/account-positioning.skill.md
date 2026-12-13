---
name: account-positioning
description: 固化账号定位与受众边界
category: common
version: 1.0.0
---

# 账号定位 Skill

## 功能说明
基于用户背景与内容方向，沉淀账号的身份定义、内容边界、目标受众与价值承诺，形成可复用的账号定位文档。

## 输入格式
```json
{
  "user_profile": "用户基本信息（职业、经历、能力）",
  "content_direction": "内容方向与赛道",
  "target_platform": "目标平台",
  "goals": "阶段目标"
}
```

## 输出格式
```json
{
  "identity_statement": "你是谁",
  "topic_scope": "讲什么",
  "target_audience": "给谁看",
  "value_proposition": "核心价值承诺",
  "content_boundaries": "不做什么",
  "positioning_doc": "结构化账号定位文档"
}
```

## 处理逻辑
1. 解析用户经历与优势，提炼可被感知的人设标签。
2. 将内容方向拆分为核心主题、延展主题、禁区主题。
3. 按平台与目标反推受众分层（核心受众/潜在受众）。
4. 输出一句话定位 + 三句话解释 + 可执行边界。

## 使用示例
输入：产品经理转型内容创作者，方向为 AI 提效与个人成长。
输出：定位为“面向职场知识工作者的 AI 实战教练”，重点讲工具落地与工作流，不做纯新闻搬运。

## 注意事项
- 避免“泛定位”，必须有明确受众与场景。
- 定位文档每月复审一次，随数据迭代。
