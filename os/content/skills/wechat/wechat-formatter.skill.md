---
name: wechat-formatter
version: 1.0.0
description: 为公众号文章生成符合Nia审美风格的HTML格式，包括金句高亮、排版设计等
author: Nia
tags: [wechat, formatting, design]
---

# 公众号格式化技能

## 输入格式

```json
{
  "content": "文章Markdown内容",
  "theme": "文章主题关键词（如：科技人文、职场、AI伦理等）",
  "key_sentences": ["金句1", "金句2"] // 可选，如不提供则自动识别
}
```

## 审美风格原则

基于Nia审美体系：
- **视觉人格**：冷静、商务、干净、nerd、高傲、干练，带少量甜酷与反规则
- **色彩体系**：
  - 背景：冷白/冷灰（#F7F7F7, #FAFAFA）
  - 文字：纯黑/深灰黑（#111111, #222222）
  - 高亮：低饱和冷粉（#E7CCD9）或冷紫（#C7C0E4），同一文章只用其一
- **结构逻辑**：极简、大留白、稳定对称 + 局部解构（10-20%）
- **字体**：无衬线、干净、中等偏细
- **文案气质**：稳定、克制、理性、短句

## 格式化规则

### 1. 整体布局
- 容器宽度：最大700px，居中
- 背景色：#FAFAFA（冷白）
- 内容区背景：纯白
- 边距：上下40px，左右24px
- 行高：1.8-2.0（松弛感）

### 2. 文字样式
- 正文：16px，#222222，行高1.8
- 段落间距：20-24px（大留白）
- 小标题（h3）：18px，#111111，加粗，上边距30px，下边距15px
- 引言/副标题：14px，#888888，斜体，行高1.6

### 3. 金句高亮
**识别标准**：
- 观点锋芒强的句子
- 反常识/反规则的表达
- 情感钩子
- 可独立传播的短句（15-30字）

**高亮样式**（根据主题选择）：
- **科技/理性主题**：使用冷紫（#C7C0E4）
  - 左侧竖线：3px solid #C7C0E4
  - 背景：#F5F3FA（极淡紫）
  - 文字：#111111，略加粗

- **人文/情感主题**：使用冷粉（#E7CCD9）
  - 左侧竖线：3px solid #E7CCD9
  - 背景：#FAF5F7（极淡粉）
  - 文字：#111111，略加粗

**使用规则**：
- 每篇文章2-4个金句高亮
- 分布均匀，不集中在开头或结尾
- 同一文章只用一种高亮色

### 4. 解构元素（局部反规则）
在稳定布局中加入1-2个解构细节（占比10-20%）：

**选项A - 斜切分割线**：
```html
<div style="width: 60%; height: 2px; background: linear-gradient(90deg, #D9DCE0 0%, transparent 100%); margin: 30px 0 30px 0; transform: skewX(-5deg);"></div>
```

**选项B - 不对称引用块**：
```html
<blockquote style="border-left: 4px solid #C7C0E4; padding: 12px 20px 12px 16px; margin: 24px 0 24px 8px; background: #F7F7F7;">
  引用内容
</blockquote>
```

**选项C - 错位数据块**：
```html
<div style="background: #F7F7F7; padding: 16px 20px; margin: 20px 0 20px 12px; border-left: 2px solid #111111;">
  数据或关键信息
</div>
```

### 5. 开篇设计
- 副标题/引言：斜体、灰色、居中或左对齐
- 与正文之间留白30-40px
- 可选：添加一条细分割线（1px, #E0E0E0）

### 6. 段落处理
- 避免连续3段以上的长段落
- 适当使用短段落（1-2句）制造节奏
- 数据段落可用浅灰背景块区分

### 7. 结尾设计
- 最后一段与正文保持一致
- 可选：添加一个极简的结束符号（如 "—"）
- 不使用花哨的结尾装饰

## 输出格式

生成完整的HTML代码，包含：
1. 完整的section容器
2. 所有样式内联（inline style）
3. 确保UTF-8编码（中文不转义）
4. 响应式设计（移动端友好）

## 示例输出结构

```html
<section style="max-width: 700px; margin: 0 auto; background: #FAFAFA; padding: 40px 24px; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', sans-serif;">

  <!-- 引言 -->
  <p style="font-size: 14px; color: #888; font-style: italic; text-align: center; margin-bottom: 40px;">
    副标题或引言
  </p>

  <!-- 正文段落 -->
  <p style="font-size: 16px; color: #222; line-height: 1.8; margin: 20px 0;">
    正文内容...
  </p>

  <!-- 金句高亮 -->
  <div style="border-left: 3px solid #C7C0E4; background: #F5F3FA; padding: 16px 20px; margin: 24px 0; font-size: 16px; color: #111; font-weight: 500;">
    这是一个金句，需要被高亮显示。
  </div>

  <!-- 小标题 -->
  <h3 style="font-size: 18px; color: #111; font-weight: bold; margin: 30px 0 15px 0;">
    小标题
  </h3>

  <!-- 解构元素：斜切分割线 -->
  <div style="width: 60%; height: 2px; background: linear-gradient(90deg, #D9DCE0 0%, transparent 100%); margin: 30px 0; transform: skewX(-5deg);"></div>

  <!-- 数据块 -->
  <div style="background: #F7F7F7; padding: 16px 20px; margin: 20px 0 20px 12px; border-left: 2px solid #111;">
    <p style="font-size: 16px; color: #222; line-height: 1.6; margin: 0;">
      关键数据或信息
    </p>
  </div>

</section>
```

## 主题适配规则

根据文章主题选择设计元素：

### 科技/理性主题
- 高亮色：冷紫（#C7C0E4）
- 解构元素：直线、数据块
- 分割线：冷灰渐变
- 整体更冷静、结构化

### 人文/情感主题
- 高亮色：冷粉（#E7CCD9）
- 解构元素：斜切线、不对称引用
- 分割线：可略带弧度
- 整体稍温暖但保持克制

### 职场/商务主题
- 高亮色：冷紫（#C7C0E4）
- 解构元素：最小化，保持稳定
- 强调数据块和结构化信息
- 最干练、最商务

## 注意事项

1. **编码问题**：确保所有中文字符不被转义为Unicode序列
2. **移动端适配**：使用相对单位，确保在手机上可读
3. **克制原则**：宁可少用装饰，不要过度设计
4. **一致性**：同一篇文章保持风格统一
5. **留白优先**：当不确定时，选择更多留白

## 输出示例

输入主题为"AI伦理"的文章后，输出应：
- 使用冷紫高亮（科技理性主题）
- 识别2-3个关键金句
- 添加1个斜切分割线作为解构元素
- 数据段落使用灰色背景块
- 整体保持冷静、克制、nerd的气质
