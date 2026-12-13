---
name: article-format-fix
description: 修复公众号文章格式，符合Nia风格规范
category: wechat
version: 1.0.0
---

# 公众号文章格式修复 Skill

## 功能说明
自动修复公众号文章的格式问题，确保符合Nia风格规范（无引号、无冒号、无加粗标记等）。

## 输入格式
```json
{
  "markdown_file": "文章Markdown文件路径",
  "highlights": ["需要紫色高亮的关键词列表"],
  "key_sentences": ["需要缩进背景色的重点句列表"]
}
```

## 输出格式
```json
{
  "fixed_markdown": "修复后的Markdown内容",
  "fix_log": [
    "删除了 107 处引号",
    "替换了 45 处冒号为逗号",
    "修复了加粗标记内的标点符号"
  ],
  "lint_result": {
    "passed": true,
    "warnings": []
  }
}
```

## 处理逻辑

### 1. 格式清理
- 删除所有引号（中英文：""、""）
- 替换所有冒号为逗号（中英文：：、:）
- 删除所有加粗标记（**）
- 删除破折号（——、—）
- 删除列表标记（- ）
- 修复行首标点符号（移到上一行末尾）

### 2. 样式标记
- 添加紫色高亮：用HTML `<span style="color:#9B8FD9;font-weight:500;">` 标记关键词
- 添加重点句格式：用HTML `<p style="background:#F5F3FF;padding:15px 20px;...">` 标记重点句

### 3. 格式检查
运行lint规则验证：
- R26: 禁止英文引号
- R27: 禁止英文括号
- R28: 加粗内不含标点
- R29: 标题内不含加粗
- R30: 行首不含标点

## 使用示例

### 输入
```markdown
### 一、这是**标题**

这是一段"带引号"的文字：测试内容。

**外包式信任。**
```

### 输出
```markdown
### 一、这是标题

这是一段带引号的文字，测试内容。

<span style="color:#9B8FD9;font-weight:500;">外包式信任</span>。
```

## 调用方式

### 通过Python模块
```python
from integrations.wechat.layout.markdown_fixer import fix_markdown_format

content = Path("article.md").read_text()
fixed_content, logs = fix_markdown_format(content)

for log in logs:
    print(f"  - {log}")
```

### 通过Workflow
集成在 `wechat_article_workflow.py` 中：
```python
# 生成正文后自动执行
fixed_body, fixes = fix_markdown_format(body)
```

## 技术实现

### 核心模块
- `integrations/wechat/layout/markdown_fixer.py` - 自动修复器
- `integrations/wechat/layout/layout_rules.py` - 格式检查器
- `integrations/wechat/layout/layout_rules_nia.yaml` - 规则配置

### 工作流程
```
原始Markdown
    ↓
格式清理（删除引号、冒号、加粗等）
    ↓
样式标记（紫色高亮、重点句）
    ↓
格式检查（lint验证）
    ↓
输出修复后的Markdown
```

## 注意事项

### 1. HTML标签的使用
- 微信公众平台会剥除class属性，只能使用inline style
- 紫色色值 `#9B8FD9` 确保在暗黑模式下可见（需 ≥ #333）

### 2. 关键词标记
- 每个关键词只标记第一次出现
- 标记前确保关键词存在于文本中

### 3. 重点句格式
- 使用浅紫背景 `#F5F3FF` 增强视觉层次
- 左侧边框 `3px solid #9B8FD9` 作为视觉锚点
- padding确保内容不贴边

### 4. 兼容性
- 修复后的HTML可以直接粘贴到微信编辑器
- 不依赖外部CSS或JavaScript

## 相关文档
- [FORMAT_RULES.md](../../../integrations/wechat/layout/FORMAT_RULES.md) - 完整格式规则说明
- [wechat-workflow.md](../../../docs/wechat-workflow.md) - 工作流程文档
