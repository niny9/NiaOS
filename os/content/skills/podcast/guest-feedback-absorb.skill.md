---
name: guest-feedback-absorb
description: 吸收嘉宾反馈更新访谈大纲
category: podcast
version: 1.0.0
---

# 嘉宾修改吸收 Skill

## 功能说明
将嘉宾对大纲 v1 的反馈结构化吸收，输出一致性更高的大纲 v2。

## 输入格式
```json
{
  "outline_v1": "初版大纲",
  "guest_feedback": "嘉宾修改意见",
  "editorial_constraints": "编辑原则"
}
```

## 输出格式
```json
{
  "outline_v2": "更新后大纲",
  "change_log": ["变更记录"],
  "unresolved_items": ["待确认项"]
}
```

## 处理逻辑
1. 将反馈分类为新增/删减/改写/风险规避。
2. 合并到原结构并检查逻辑连贯性。
3. 标记冲突项与需二次确认项。
4. 输出版本差异清单。

## 使用示例
输入：嘉宾要求删去敏感段落并补充案例。
输出：大纲 v2 + 明确删改记录。

## 注意事项
- 修改后需保持节目定位不漂移。
- 不能因迎合反馈而损失核心问题。
