---
name: evidence-material
description: 整理论据与引用来源
category: wechat
version: 1.0.0
---

# 资料论据 Skill

## 功能说明
根据文章结构整理事实、数据、案例与引用来源，形成可追溯论据清单。

## 输入格式
```json
{
  "article_outline": "文章结构",
  "research_scope": "检索范围",
  "source_preferences": "来源偏好"
}
```

## 输出格式
```json
{
  "evidence_list": [
    {
      "section": "对应章节",
      "claim": "支撑观点",
      "evidence": "论据内容",
      "source": "引用来源"
    }
  ],
  "source_summary": "来源分布"
}
```

## 处理逻辑
1. 按章节反推所需证据类型。
2. 收集并筛选高可信来源。
3. 为每条论据绑定具体观点。
4. 标注来源级别与时效性。

## 使用示例
输入：一篇技术社会影响文章结构。
输出：逐章节论据清单和引用链接。

## 注意事项
- 证据要服务观点，不做材料堆砌。
- 优先一手来源或权威二手来源。
