---
name: wechat-image-strategy
version: 1.0.0
description: 为公众号文章制定配图策略，确保风格统一且有信息价值
author: Nia
tags: [wechat, image, strategy]
---

# 公众号配图策略 Skill

## 功能说明
分析文章内容，判断哪些位置需要配图，以及需要什么类型的图片。确保配图有信息含量，风格统一，不为配图而配图。

## 输入格式
```json
{
  "article_content": "文章全文",
  "article_theme": "文章主题（如：AI客服、职场焦虑、科技伦理等）",
  "visual_style": "视觉风格偏好（如：冷静商务、温暖人文、科技未来等）"
}
```

## 输出格式
```json
{
  "image_strategy": {
    "total_images": 2,
    "unified_style": {
      "style_description": "统一的视觉风格描述",
      "color_palette": ["#颜色1", "#颜色2", "#颜色3"],
      "mood": "整体情绪基调（如：冷静、温暖、紧张等）",
      "composition": "构图风格（如：极简、对比、叙事等）"
    },
    "images": [
      {
        "position": "第X段后",
        "type": "data_visualization|emotion_rendering|concept_illustration",
        "purpose": "配图目的说明",
        "content_description": "图片应该展示什么内容",
        "prompt": "豆包生图的完整prompt",
        "reasoning": "为什么这里需要配图"
      }
    ]
  },
  "no_image_sections": [
    {
      "section": "第X段",
      "reason": "为什么这里不需要配图"
    }
  ]
}
```

## 配图判断标准

### 需要配图的情况

**1. 数据可视化需求**
- 文章中有重要的统计数据、对比数据
- 数据关系复杂，用图表更清晰
- 例：78% vs 56%的满意度对比、200万岗位消失的趋势图

**2. 核心概念说明**
- 抽象概念需要具象化
- 复杂流程需要示意图
- 例：AI+人工混合模式的工作流程

**3. 情绪渲染（适度使用）**
- 文章的情感高潮点
- 需要视觉冲击来强化观点
- 例：人机对比的情感落差、岗位消失的冲击感

**4. 场景还原**
- 具体的故事场景需要画面感
- 帮助读者代入
- 例：客服工作场景、用户求助场景

### 不需要配图的情况

**1. 纯观点论述**
- 文字本身已经足够清晰
- 配图反而会分散注意力
- 例：价值观讨论、哲学思考

**2. 过渡段落**
- 承上启下的连接段落
- 配图会打断阅读节奏

**3. 故事细节**
- 文字描述已经很生动
- 读者的想象空间更重要

**4. 结尾总结**
- 通常不需要配图
- 保持文字的力量感

## 风格统一原则

### 1. 视觉语言一致性
**同一篇文章的所有配图必须保持：**
- 相同的色调体系（冷色/暖色/中性色）
- 相同的构图风格（极简/复杂/对称/不对称）
- 相同的绘画风格（扁平/写实/插画/3D）
- 相同的情绪基调（冷静/温暖/紧张/希望）

### 2. Prompt设计策略
**为确保风格统一，所有图片的prompt应该：**
- 共享相同的风格描述词（如："minimalist flat design"、"cold color palette"）
- 共享相同的视角和构图规则（如："top-down view"、"centered composition"）
- 共享相同的色彩限制（如："use only blue, gray, and white"）
- 只改变具体的内容描述，不改变风格框架

**Prompt模板结构**：
```
[统一风格前缀] + [具体内容描述] + [统一风格后缀]
```

**重要规则**：
- ⚠️ **数字信息必须用中文**：图片中的数字、百分比、统计数据等必须在prompt中明确要求使用中文显示
- 例如："7800个岗位"、"78%满意度"、"200万从业者"等，不要写成"7800 positions"、"78% satisfaction"

**示例**：
```
统一风格前缀：
"Minimalist flat design illustration, cold color palette with blue (#4A90E2), gray (#E0E0E0), and white, clean composition, professional business style"

图片1内容：
"showing AI chatbot interface on left and human customer service representative on right, contrast between cold technology and warm human interaction, with Chinese text showing 56% vs 78% satisfaction rates (56%满意度 vs 78%满意度)"

图片2内容：
"showing data visualization of job displacement, bar chart with declining numbers, abstract representation of workforce reduction, with Chinese labels: 7800个岗位 (IBM), 700名客服 (Klarna), 200万从业者 (中国)"

统一风格后缀：
"high quality, modern, suitable for business article, 16:9 aspect ratio, all text and numbers in Chinese"
```

### 3. 配图数量控制
- **短文（1000-1500字）**：0-1张图
- **中文（1500-2500字）**：1-2张图
- **长文（2500-3500字）**：2-3张图
- **超长文（3500+字）**：最多4张图

**原则**：宁少勿多，每张图都要有明确的信息价值

## 主题适配规则

### 科技/理性主题
**视觉风格**：
- 色调：冷色系（蓝、灰、白）
- 构图：几何、对称、极简
- 情绪：冷静、专业、未来感

**配图类型偏好**：
- 数据可视化（图表、趋势图）
- 概念示意图（流程图、对比图）
- 科技场景（界面、设备、抽象科技元素）

**Prompt风格关键词**：
`minimalist, geometric, cold color palette, professional, data-driven, tech-focused, clean lines, modern`

### 人文/情感主题
**视觉风格**：
- 色调：暖色系或中性色（米色、浅粉、灰）
- 构图：自然、不对称、有呼吸感
- 情绪：温暖、共鸣、人性化

**配图类型偏好**：
- 场景还原（人物、环境、互动）
- 情绪渲染（表情、氛围、对比）
- 隐喻图像（象征性画面）

**Prompt风格关键词**：
`warm tones, human-centered, emotional, natural composition, soft lighting, relatable, storytelling`

### 职场/商务主题
**视觉风格**：
- 色调：商务色（深蓝、灰、白、少量金色）
- 构图：稳定、对称、专业
- 情绪：干练、可信、权威

**配图类型偏好**：
- 数据图表（业绩、趋势、对比）
- 商务场景（办公室、会议、工作状态）
- 概念图（战略、流程、框架）

**Prompt风格关键词**：
`professional, business-style, corporate colors, clean, authoritative, data-focused, structured`

## 特殊情况处理

### 1. 混合主题文章
如果文章同时涉及科技和人文（如本次的AI客服文章）：
- 选择一个主导风格（通常是文章的核心立场）
- 在主导风格内适度融合另一种元素
- 例：以冷静科技风格为主，但在色彩上略微温暖化

### 2. 无明显配图需求的文章
- 可以只配封面图，正文不配图
- 或者只在文章中部配1张情绪渲染图作为节奏调节
- 不要强行配图

### 3. 数据密集型文章
- 优先考虑数据可视化图表
- 可以将多个相关数据整合到一张图中
- 避免每个数据点都配一张图

## 输出示例

**输入**：AI客服替代人工客服的文章（2400字）

**输出**：
```json
{
  "image_strategy": {
    "total_images": 2,
    "unified_style": {
      "style_description": "冷静商务风格，以科技蓝和冷灰为主色调，极简几何构图，专业克制的情绪基调",
      "color_palette": ["#4A90E2", "#E0E0E0", "#FFFFFF", "#2C3E50"],
      "mood": "冷静、专业、略带人文关怀",
      "composition": "对称或中心构图，留白充足，几何元素"
    },
    "images": [
      {
        "position": "第2段后（消失的岗位章节）",
        "type": "data_visualization",
        "purpose": "可视化200万岗位消失的数据冲击",
        "content_description": "展示客服岗位数量下降趋势，AI替代的比例，用简洁的图表形式",
        "prompt": "Minimalist flat design illustration, cold color palette with blue (#4A90E2), gray (#E0E0E0), and white, clean composition, professional business style. Data visualization showing customer service job decline from 2020 to 2027, bar chart or line graph with declining trend, abstract representation of workforce reduction, AI vs human ratio comparison. High quality, modern, suitable for business article, 16:9 aspect ratio.",
        "reasoning": "这一段有大量数据（7800岗位、700客服、200万从业者），用图表可以让数据更有冲击力"
      },
      {
        "position": "第4段后（被转嫁的成本章节）",
        "type": "concept_illustration",
        "purpose": "对比AI客服和人工客服的体验差异",
        "content_description": "左右对比构图，左侧是冰冷的AI界面，右侧是温暖的人工服务，体现情感温度的差异",
        "prompt": "Minimalist flat design illustration, cold color palette with blue (#4A90E2), gray (#E0E0E0), and white, clean composition, professional business style. Split composition showing AI chatbot interface on left (cold, geometric, screen-based) and human customer service representative on right (warmer tones, human silhouette), contrast between technology and human touch, satisfaction rate comparison 56% vs 78%. High quality, modern, suitable for business article, 16:9 aspect ratio.",
        "reasoning": "这一段讨论用户体验差异和情感成本，对比图可以直观展示AI和人工的差异"
      }
    ]
  },
  "no_image_sections": [
    {
      "section": "第6段（消失的温度）",
      "reason": "这段是个人故事和情感描述，文字本身已经很有画面感，配图反而会削弱读者的想象空间"
    },
    {
      "section": "第8段（重新定义价值）",
      "reason": "这段是观点论述和价值讨论，文字表达已经足够清晰，不需要视觉辅助"
    },
    {
      "section": "结尾段落",
      "reason": "结尾是反思和提问，保持文字的力量感更合适"
    }
  ]
}
```

## 注意事项

1. **风格统一是第一优先级**：宁可少配图，也不要风格跳跃
2. **信息价值优先**：每张图都要回答"为什么这里需要图"
3. **不标注"示意图"**：AI生成图不需要特别说明
4. **豆包生图需确认**：生成prompt后，先向用户确认是否生成，避免不必要的费用
5. **移动端适配**：所有图片建议16:9或4:3比例，确保手机上显示良好
6. **⚠️ 数字信息用中文**：图片中的所有数字、百分比、统计数据必须在prompt中明确要求使用中文显示，并在prompt中直接写出中文文本（如"78%满意度"、"200万从业者"）

## 工作流程

1. **分析文章**：识别数据点、情感高潮、核心概念
2. **判断需求**：哪些地方真正需要配图
3. **确定数量**：根据文章长度和信息密度
4. **设计风格**：基于文章主题确定统一的视觉风格
5. **生成prompt**：使用统一的风格框架，只改变内容描述
6. **用户确认**：展示配图策略，确认后再调用豆包API
7. **生成图片**：批量生成，确保风格一致
8. **插入文章**：在合适的位置插入图片
