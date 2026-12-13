---
name: xiaohongshu-subtitle-generation
version: 1.0.0
description: 小红书视频字幕生成 - 三种方案（TransSub/OpenAI API/faster-whisper）
author: Nia
tags: [xiaohongshu, subtitle, whisper, transcription]
---

# 小红书视频字幕生成 Skill

## 🎯 三种方案对比

| 方案 | 优势 | 劣势 | 推荐度 |
|------|------|------|--------|
| **TransSub GUI** | ✅ 易用<br>✅ 完全本地<br>✅ Metal GPU 加速<br>✅ 支持翻译 | ⚠️ 需要手动操作 | ⭐⭐⭐⭐⭐ |
| **OpenAI API** | ✅ 精度高<br>✅ 无需下载模型<br>✅ 可自动化 | ⚠️ 需要 API Key<br>⚠️ 按量付费 | ⭐⭐⭐⭐ |
| **faster-whisper** | ✅ 完全免费<br>✅ 可自动化<br>✅ 完全本地 | ⚠️ 需要下载模型<br>⚠️ 网络问题 | ⭐⭐⭐ |

---

## 方案1：TransSub（推荐）✅

### 安装

```bash
# 1. 下载 TransSub
# https://github.com/ethanzylin/TransSub/releases/download/v0.2/TransSub_v0.2.dmg

# 2. 运行安装脚本（自动配置）
curl -O https://github.com/ethanzylin/TransSub/releases/download/v0.2/install_zh.sh
bash install_zh.sh
```

### 使用流程

```bash
# 1. 打开 TransSub.app
# 2. 导入视频文件
# 3. 选择 Whisper 模型（推荐 medium）
# 4. 点击"开始转写"
# 5. 导出 SRT 文件

# 6. 视频剪辑
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4" \
  --srt "/path/to/subtitle.srt"
```

### 优势

- ✅ **GUI 界面**：易用，无需命令行
- ✅ **完全本地**：隐私安全，视频不上传
- ✅ **Metal GPU 加速**：Apple Silicon 优化
- ✅ **支持翻译**：Ollama 本地翻译或 OpenAI API
- ✅ **高精度**：基于 Whisper 模型

---

## 方案2：OpenAI Whisper API

### 安装

```bash
pip3 install openai
```

### 使用

```bash
# 设置 API Key
export OPENAI_API_KEY='your-api-key'

# 生成字幕
python3 <旧版Content-OS目录>/auto-subtitle-openai.py \
  --video "/path/to/video.mp4"

# 视频剪辑
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4" \
  --srt "/path/to/video.srt"
```

### 优势

- ✅ **高精度**：OpenAI 官方模型
- ✅ **无需下载模型**：直接调用 API
- ✅ **可自动化**：集成到脚本中
- ✅ **快速**：云端处理

### 成本

- 价格：$0.006 / 分钟
- 示例：10分钟视频 = $0.06（约 ¥0.4）

---

## 方案3：faster-whisper（本地）

### 安装

```bash
pip3 install faster-whisper
```

### 使用

```bash
# 生成字幕（首次使用会自动下载模型）
python3 <旧版Content-OS目录>/auto-subtitle-generator.py \
  --video "/path/to/video.mp4" \
  --model base \
  --language zh

# 视频剪辑
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4" \
  --srt "/path/to/video.srt"
```

### 模型选择

| 模型 | 大小 | 精度 | 速度 | 推荐场景 |
|------|------|------|------|----------|
| tiny | 75MB | ⭐⭐ | ⚡⚡⚡ | 快速测试 |
| base | 142MB | ⭐⭐⭐ | ⚡⚡ | 日常使用 |
| small | 466MB | ⭐⭐⭐⭐ | ⚡ | 高质量 |
| medium | 1.5GB | ⭐⭐⭐⭐⭐ | 🐢 | 最佳精度 |

### 注意事项

⚠️ **首次使用需要下载模型**，可能遇到网络问题。

**解决方法**：
1. 使用 TransSub（已内置模型）
2. 使用 OpenAI API（无需下载）
3. 手动下载模型到 `~/.cache/huggingface/hub/`

---

## 🔄 完整工作流

### 推荐流程（TransSub）

```
1. 录制视频 → 保存为 .mp4
2. TransSub 提取字幕 → 自动生成 .srt
3. 标记片段 → 在SRT中添加 KEEP 标记（可选）
4. 视频剪辑 → python3 xiaohongshu-video-edit.py
5. 上传小红书 → 使用生成的视频和封面
```

### 自动化流程（OpenAI API）

```bash
#!/bin/bash
# 一键生成小红书视频

VIDEO="/path/to/video.mp4"

# 1. 生成字幕
python3 auto-subtitle-openai.py --video "$VIDEO"

# 2. 视频剪辑
python3 xiaohongshu-video-edit.py \
  --video "$VIDEO" \
  --srt "${VIDEO%.mp4}.srt"

echo "✅ 完成！"
echo "视频: ${VIDEO%.mp4}-xiaohongshu.mp4"
echo "封面: ${VIDEO%.mp4}-xiaohongshu-cover.jpg"
```

---

## 📊 性能对比

### 测试视频：8分钟，165MB

| 方案 | 转写时间 | 精度 | 成本 |
|------|----------|------|------|
| TransSub (medium) | ~3分钟 | ⭐⭐⭐⭐⭐ | 免费 |
| OpenAI API | ~30秒 | ⭐⭐⭐⭐⭐ | ¥0.3 |
| faster-whisper (base) | ~5分钟 | ⭐⭐⭐⭐ | 免费 |

---

## 🚨 常见问题

### Q1: TransSub 下载模型失败？

**A**: 使用安装脚本自动下载：
```bash
bash install_zh.sh
```

### Q2: faster-whisper 网络错误？

**A**: 推荐使用 TransSub 或 OpenAI API。

### Q3: OpenAI API 太贵？

**A**:
- 8分钟视频只需 ¥0.3
- 或使用免费的 TransSub

### Q4: 字幕不准确？

**A**:
1. 使用更大的模型（medium 或 large）
2. 确保音频清晰
3. 手动修正 SRT 文件

---

## 📝 SRT 文件格式

```srt
1
00:00:01,000 --> 00:00:03,000
这是第一句字幕

2
00:00:03,000 --> 00:00:05,000
这是第二句字幕
KEEP

3
00:00:05,000 --> 00:00:08,000
这是第三句字幕
```

**标记说明**：
- `KEEP` - 保留此片段（用于片段提取）
- 无标记 - 正常字幕

---

## 🔗 相关工具

- **TransSub**: https://github.com/ethanzylin/TransSub
- **OpenAI Whisper API**: https://platform.openai.com/docs/guides/speech-to-text
- **faster-whisper**: https://github.com/SYSTRAN/faster-whisper

---

生成时间：2026-05-26
版本：v1.0.0
