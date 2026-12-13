---
name: topic-recommendation
description: 生成每日小红书选题推荐
category: xiaohongshu
version: 1.0.0
---

# 小红书选题推荐 Skill

## 功能说明
结合热点、同行与历史表现，每天输出 3 个可执行选题及推荐理由。

## 输入格式
```json
{
  "hotspot_monitoring_data": "热点监控数据",
  "competitor_account_data": "同行账号数据",
  "historical_performance": "历史表现数据",
  "account_positioning": "账号定位"
}
```

## 输出格式
```json
{
  "topics": [
    {
      "topic_name": "选题名",
      "hook": "爆点",
      "target_audience": "目标人群",
      "content_promise": "内容承诺",
      "deliverable": "可交付物",
      "risk": "风险",
      "recommendation_index": 0,
      "suggested_format": "建议形式",
      "score": 0,
      "reason": "推荐理由"
    }
  ]
}
```

## 处理逻辑
1. 从热点池筛出与账号定位重叠的主题。
2. 分析同行覆盖度，优先选择差异化切口。
3. 结合历史表现估算可执行性与转化潜力。
4. 输出 3 个排序选题。

## 使用示例
输入：AI 工具赛道近 7 天热点。
输出：3 个可拍选题，含形式建议与风险提示。

## 注意事项
- 推荐必须可执行，避免空泛热点。
- 至少 1 个选题为稳健型，避免全押趋势。
