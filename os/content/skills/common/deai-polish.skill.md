---
name: deai-polish
description: 去除机械表达并增强人文温度
category: common
version: 1.0.0
---

# 去 AI 味润色 Skill

## 功能说明
将 AI 生成内容转为更自然、有人味、可读性更强的表达，不改变原始观点与事实。

## 输入格式
```json
{
  "ai_content": "AI 生成内容",
  "target_tone": "目标语气",
  "audience": "目标受众",
  "platform": "发布平台"
}
```

## 输出格式
```json
{
  "humanized_content": "润色后内容",
  "rewriting_notes": "关键改写点",
  "removed_ai_patterns": "移除的 AI 句式"
}
```

## 处理逻辑
1. 识别并替换机械模板句与重复连接词。
2. 增强口语化节奏与情境化表达。
3. 保留观点骨架，优化情感温度与语义精度。
4. 进行通读，确保自然且不失专业性。

## 使用示例
输入：高度模板化的“首先其次最后”文本。
输出：更接近真实作者表达的连续叙述。

## 注意事项
- 不得虚构案例或数据来“显得真实”。
- 润色后仍应保持信息密度。
