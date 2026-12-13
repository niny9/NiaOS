---
name: podcast-workflow
version: 1.0.0
description: 播客完整工作流 - 从录制到发布的全流程自动化（含AI审稿）
author: Nia
tags: [podcast, workflow, ai-review, auto-edit, publishing]
---

# 播客完整工作流 Skill

## 🎯 完整工作流

```
录制 → 转写 → AI审稿 → 剪辑 → 试听 → 手动优化 → 重剪 → 发布
```

---

## 📋 详细步骤

### 步骤1：录制访谈
- 使用录音设备录制
- 保存为高质量音频（WAV/MP3）

### 步骤2：转写音频
**工具**：飞书妙记 / 讯飞听见 / 剪映

**输出**：SRT字幕文件（带时间戳）

### 步骤3：放入固定文件夹
```bash
<素材目录>/播客剪辑正文/
└── {期数}.{标题}/
    ├── {标题}.mp3  # 原始音频
    └── {标题}.srt  # 转写字幕
```

### 步骤4：第一次剪辑（自动AI审稿）
```bash
python3 <旧版Content-OS目录>/podcast-auto-edit.py --episode 19
```

**自动执行**：
1. ✅ AI审稿（Codex自动检测语病和口误）
2. ✅ 生成 `{标题}-ai-reviewed.srt`（带DS/DE标注）
3. ✅ 提取高光片段
4. ✅ 添加开头配乐 + 通用开头 + 主持人开场
5. ✅ 删除静音和口癖
6. ✅ 应用AI标注的DS/DE
7. ✅ 添加结尾配乐 + 结尾话术
8. ✅ 音频标准化（-16 LUFS）

**输出**：`{标题}-final.mp3`

### 步骤5：试听检查
```bash
open "<当期素材目录>/episode-final.mp3"
```

**检查内容**：
- 开头配乐是否合适
- 高光片段是否吸引人
- 正片是否流畅
- 是否有AI没发现的问题

### 步骤6：手动优化（如需要）
**编辑SRT文件**：
```bash
code "<当期素材目录>/episode.srt"
```

**添加DS/DE标注**：
```srt
46
00:05:25,000 --> 00:05:30,000
嘉宾：嗯...这个...
DS

47
00:05:30,000 --> 00:05:35,000
嘉宾：我觉得...呃...
DE
```

### 步骤7：二次剪辑
```bash
python3 <旧版Content-OS目录>/podcast-auto-edit.py --episode 19 --recut
```

**输出**：`{标题}-final-v2.mp3`

### 步骤8：发布到小宇宙
**需要准备**：
- 标题（≤30字）
- Show Notes（摘要、时间轴、嘉宾介绍）
- 封面图

**使用其他skill生成**：
```bash
# 生成发布文案（TODO: 创建此skill）
python3 content-os.py skill run podcast-publish-copy --episode 19
```

---

## 🎬 剪辑结构

```
开头部分（有配乐，25%音量）：
  配乐 + 高光片段1、2、3 + 通用开头话术 + 主持人开场
  ↓ 配乐停止

正片部分（无配乐）：
  嘉宾自我介绍开始...
  （删除静音、口癖、AI标注的DS/DE、手动标注的DS/DE）

结尾部分（有配乐，25%音量）：
  配乐 + 结尾话术
```

---

## 📁 固定文件夹结构

```
<素材目录>/
├── 通用播客素材/                    # 固定的开头结尾配乐
│   ├── 2026-01_播客_通用模板_音频_播客配乐.mp3
│   ├── 通用开头.mp3
│   └── 通用结尾.mp3
│
└── 播客剪辑正文/                     # 各期播客
    └── {期数}.{标题}/               # 如：19.网名/
        ├── {标题}.mp3               # 原始音频
        ├── {标题}.srt               # 转写字幕
        ├── {标题}-ai-reviewed.srt   # AI审稿后（自动生成）
        ├── {标题}-final.mp3         # 第一版
        └── {标题}-final-v2.mp3      # 第二版（如有）
```

---

## 🤖 AI审稿功能

### 自动检测的问题

1. **明显口误**：说错话、语法错误
2. **过长停顿**：连续的"嗯...啊...这个..."（超过3秒）
3. **无意义重复**：同一句话重复2次以上
4. **卡顿重启**：说到一半重新开始

### 不会删除的内容

1. 短暂的停顿词（1-2个"嗯"）
2. 正常的口语表达
3. 自然的对话节奏
4. 有意义的重复强调

### AI审稿原则

- ✅ 只标注明显的问题
- ✅ 保持对话的自然流畅
- ✅ 人工审核后再应用
- ⚠️ AI是辅助工具，不是替代人工

---

## 📝 标注语法

### DS/DE（删除片段）
```srt
DS  # Delete Start
要删除的内容
DE  # Delete End
```

### HL（高光片段）
```srt
HL  # Highlight
这是一句金句
```

---

## 🚀 快速命令

```bash
# 第一次剪辑（自动AI审稿）
python3 <旧版Content-OS目录>/podcast-auto-edit.py --episode 19

# 二次剪辑（基于手动标注）
python3 <旧版Content-OS目录>/podcast-auto-edit.py --episode 19 --recut

# 跳过AI审稿（如Codex不可用）
python3 <旧版Content-OS目录>/podcast-auto-edit.py --episode 19 --skip-ai

# 自动剪辑最新一期
python3 <旧版Content-OS目录>/podcast-auto-edit.py

# 编辑SRT文件
code "<当期素材目录>/episode.srt"
```

---

## ⚙️ 配置参数

在 `<旧版Content-OS目录>/podcast-auto-edit.py` 中可调整：

```python
# 配乐音量
INTRO_MUSIC_VOLUME = 0.25  # 开头配乐
OUTRO_MUSIC_VOLUME = 0.25  # 结尾配乐

# 口癖检测
SILENCE_THRESHOLD = "3%"   # 静音阈值
MARGIN = "0.1s"            # 保留边距

# 主持人开场
HOST_INTRO_END = "00:00:02"  # 开场结束时间
```

---

## 📊 输出结果

### 第一次剪辑
- `{标题}-ai-reviewed.srt` - AI审稿后的字幕（带DS/DE标注）
- `{标题}-final.mp3` - 最终音频（已标准化）

### 二次剪辑
- `{标题}-final-v2.mp3` - 新版本（不覆盖v1）

### 音频规格
- 响度：-16 LUFS（播客标准）
- 峰值：-1.5dB
- 格式：MP3
- 可直接上传小宇宙

---

## 🔄 完整示例

### 第19期播客：网名

```bash
# 1. 录制 + 转写（手动）
# 文件放入：<当期素材目录>/

# 2. 第一次剪辑
cd <旧版Content-OS目录>
python3 podcast-auto-edit.py --episode 19

# 输出：
# ✅ AI审稿完成，发现3处口误
# ✅ 提取3个高光片段
# ✅ 剪辑完成：网名-final.mp3（39MB）

# 3. 试听
open "<当期素材目录>/episode-final.mp3"

# 4. 发现问题，手动标注
code "<当期素材目录>/episode.srt"
# 添加 DS/DE 标注

# 5. 二次剪辑
python3 podcast-auto-edit.py --episode 19 --recut

# 输出：
# ✅ 发现2个手动标注
# ✅ 剪辑完成：网名-final-v2.mp3（38MB）

# 6. 发布到小宇宙
# 使用生成的标题和Show Notes
```

---

## 🎓 最佳实践

1. **第一次剪辑**：信任AI审稿，让它自动处理明显问题
2. **完整试听**：听完整版，记录问题时间点
3. **精确标注**：只标注AI没发现的问题
4. **版本对比**：听v1和v2，选择最好的
5. **保留原文件**：不要删除原始音频和SRT

---

## 🚨 注意事项

1. **AI审稿需要Codex**：确保已配置Codex MCP
2. **文件命名规则**：文件夹名必须以数字开头
3. **标注格式**：DS和DE必须单独一行，成对出现
4. **保存编码**：UTF-8编码，避免中文乱码
5. **备份原文件**：第一次编辑前建议备份

---

## 📦 依赖工具

- **FFmpeg**：音频处理
- **auto-editor**：删除静音和口癖
- **Codex MCP**：AI审稿
- **Python 3**：脚本运行

安装命令：
```bash
brew install ffmpeg
pip3 install auto-editor
# Codex MCP已配置在 ~/.claude/mcp.json
```

---

## 🔗 相关Skills

- `podcast-auto-edit` - 自动剪辑（本skill的核心）
- `podcast-episode-publish` - 生成发布文案（TODO）
- `podcast-highlight-detection` - 高光片段识别
- `video-auto-edit` - 视频剪辑（小红书）

---

## 📞 故障排查

### 问题1：AI审稿失败
- 检查Codex是否可用：`codex --version`
- 使用 `--skip-ai` 跳过AI审稿

### 问题2：找不到音频文件
- 检查文件夹路径
- 确认文件夹名以数字开头

### 问题3：DS/DE标注不生效
- 检查标注格式（单独一行）
- 确认DS和DE成对出现

### 问题4：剪辑时间过长
- 正常：1小时音频需要7-10分钟
- 超过20分钟：检查音频文件是否损坏

---

## 📝 更新日志

### v1.0.0 (2026-05-26)
- ✅ 完整工作流定义
- ✅ AI审稿集成为默认步骤
- ✅ 简化标注语法（DS/DE）
- ✅ 结尾配乐混音
- ✅ 版本管理
- ✅ 固定文件夹结构

---

生成时间：2026-05-26
版本：v1.0.0
