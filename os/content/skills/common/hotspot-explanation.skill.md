---
name: hotspot-explanation
description: 拆解热点背后的时点与产业逻辑
category: common
version: 1.0.0
---

# 热点解释 Skill

## 功能说明
对热点事件进行时间节点、产业逻辑与影响分析，帮助内容从“事件描述”升级到“趋势判断”。

## 输入格式
```json
{
  "hotspot_event": "热点事件",
  "known_facts": "已知事实",
  "industry_context": "行业背景"
}
```

## 输出格式
```json
{
  "timeline_analysis": "时间节点分析",
  "industry_logic": "产业逻辑",
  "impact_analysis": "影响分析",
  "content_angles": "可用内容角度"
}
```

## 处理逻辑
1. 提取关键时间线：起因、拐点、当前状态、下一节点。
2. 分析产业角色博弈：平台、公司、用户、监管。
3. 输出短中长期影响与不确定性。
4. 生成可直接用于内容创作的解释框架。

## 使用示例
输入：某平台算法调整。
输出：说明调整动机、商业逻辑、对创作者与用户行为的影响。

## 注意事项
- 区分“事实”和“推断”，避免过度结论。
- 结论需与时间节点绑定。
