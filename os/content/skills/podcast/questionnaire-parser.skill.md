---
name: questionnaire-parser
description: 将飞书问卷解析为嘉宾画像
category: podcast
version: 1.0.0
---

# 问卷解析 Skill

## 功能说明
把飞书问卷的离散答案转成结构化嘉宾画像，便于后续访谈准备与内容策划。

## 输入格式
```json
{
  "feishu_questionnaire_data": "问卷原始数据",
  "show_theme": "节目主题",
  "host_focus": "主持人关注点"
}
```

## 输出格式
```json
{
  "guest_profile": {
    "basic_info": "基础信息",
    "career_timeline": "经历时间线",
    "expertise": "擅长领域",
    "stories": "关键故事",
    "potential_risks": "敏感点"
  }
}
```

## 处理逻辑
1. 标准化问卷字段与缺失值。
2. 提取身份、经历、观点、案例四类信息。
3. 识别可展开叙事点与风险议题。
4. 输出可直接供大纲生成调用的画像结构。

## 使用示例
输入：嘉宾填写的职业经历与观点问卷。
输出：包含职业转折、代表项目与表达偏好的画像。

## 注意事项
- 对模糊信息标记“待确认”。
- 涉及隐私字段时需脱敏。
