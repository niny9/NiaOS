---
name: rejection-memory
description: 记录并复用选题打回经验
category: common
version: 1.0.0
---

# 拒绝原因记忆 Skill

## 功能说明
把被拒选题和原因结构化沉淀，形成后续选题避坑规则。

## 输入格式
```json
{
  "rejected_topic": "被拒选题",
  "rejection_reason": "拒绝原因",
  "reviewer": "评审人",
  "context": "当时背景"
}
```

## 输出格式
```json
{
  "memory_record": {
    "rejected_topic": "被拒选题",
    "reason": "拒绝原因",
    "mapped_rule": "对应规则",
    "avoid_next_time": "下次避免方式",
    "updated_at": "更新时间"
  }
}
```

## 处理逻辑
1. 将拒绝原因映射到规则类型（定位不符/落地弱/同质化等）。
2. 提炼可执行规避动作（选题前置检查项）。
3. 生成可检索记录，按时间与规则双索引。

## 使用示例
输入：选题“泛聊科技新闻”被拒。
输出：规则映射为“定位不符”，建议改为“与用户场景相关的实操拆解”。

## 注意事项
- 记录要可检索，避免只写情绪化描述。
- 同类拒绝累计超过 3 次需更新总规则。
