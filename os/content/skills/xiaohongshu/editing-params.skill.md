---
name: editing-params
description: 生成剪辑参数 SOP 与命名规范
category: xiaohongshu
version: 1.0.0
---

# 剪辑参数 Skill

## 功能说明
为口播视频生成剪辑 SOP、关键参数与文件命名规则。

## 输入格式
```json
{
  "video_info": "口播视频信息",
  "platform_requirements": "平台参数",
  "project_name": "项目名"
}
```

## 输出格式
```json
{
  "editing_checklist": {
    "speed": "1.45x",
    "subtitles": "字幕规范",
    "highlights": "重点标注规则",
    "cover_template": "封面模板",
    "naming_rule": "命名规则"
  },
  "sop": ["步骤清单"]
}
```

## 处理逻辑
1. 固化剪辑基础参数（含 1.45 倍速）。
2. 定义字幕样式与重点标注策略。
3. 输出封面模板引用与素材命名规范。
4. 生成可执行 SOP。

## 使用示例
输入：5 分钟口播素材。
输出：完整参数清单与导出命名规范。

## 注意事项
- 参数需与平台规格一致。
- 命名规则需支持版本管理与检索。
