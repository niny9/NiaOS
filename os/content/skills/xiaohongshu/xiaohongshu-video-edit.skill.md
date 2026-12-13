---
name: xiaohongshu-video-edit
version: 1.0.0
description: 小红书视频自动剪辑 - 1.45倍速、9:16竖屏、字幕添加、片段提取
author: Nia
tags: [xiaohongshu, video-editing, ffmpeg, subtitles]
---

# 小红书视频自动剪辑 Skill V1

## 🎯 核心功能

1. **1.45倍速处理**：自动加速视频到小红书推荐速度
2. **9:16竖屏转换**：调整为1080x1920小红书推荐尺寸
3. **字幕添加**：基于SRT文件自动烧录字幕（白色字体，黑色描边，加粗）
4. **封面生成**：自动从视频第3秒提取关键帧作为封面图
5. **片段提取**：基于SRT中的KEEP标记提取指定片段
6. **文件压缩**：自动优化文件大小

---

## 📁 固定文件夹结构

```
<素材目录>/
└── 小红书视频素材/
    └── {主题}/
        ├── {标题}.mp4               # 原始视频
        ├── {标题}.srt               # 字幕文件（可选）
        └── {标题}-xiaohongshu.mp4   # 输出视频
```

---

## 🚀 使用方法

### 方法1：基础剪辑（倍速+尺寸调整）

```bash
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4"
```

**自动执行**：
- ✅ 1.45倍速处理
- ✅ 调整为1080x1920（9:16竖屏）
- ✅ 文件压缩优化

**输出**：`{原文件名}-xiaohongshu.mp4`

### 方法2：添加字幕

```bash
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4" \
  --srt "/path/to/subtitle.srt"
```

**自动执行**：
- ✅ 1.45倍速处理
- ✅ 添加字幕（白色字体，黑色描边，加粗，PingFang SC字体）
- ✅ 调整为1080x1920（9:16竖屏）
- ✅ 生成封面图（从视频第3秒提取）
- ✅ 文件压缩优化

**输出**：
- `{原文件名}-xiaohongshu.mp4` - 视频文件
- `{原文件名}-xiaohongshu-cover.jpg` - 封面图片

### 方法3：提取指定片段

在SRT文件中标记需要保留的片段：

```srt
1
00:00:10,000 --> 00:00:20,000
这是第一个片段
KEEP

2
00:00:30,000 --> 00:00:45,000
这是第二个片段
KEEP
```

然后运行：

```bash
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4" \
  --srt "/path/to/subtitle.srt"
```

**自动执行**：
- ✅ 提取标记为KEEP的片段
- ✅ 合并片段
- ✅ 1.45倍速处理
- ✅ 添加字幕
- ✅ 调整为1080x1920（9:16竖屏）

### 方法4：自定义输出文件名

```bash
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4" \
  --output "my-video.mp4"
```

---

## 📝 SRT标注语法

### KEEP标记（保留片段）

```srt
序号
开始时间 --> 结束时间
字幕内容
KEEP
```

**示例**：

```srt
1
00:00:10,000 --> 00:00:20,000
这段内容很重要
KEEP

2
00:00:25,000 --> 00:00:30,000
这段也要保留
KEEP

3
00:00:35,000 --> 00:00:40,000
这段不要（没有KEEP标记）
```

**结果**：只保留第1和第2段，第3段被删除

---

## ⚙️ 配置参数

在脚本中可以调整：

```python
# 倍速比例
SPEED_RATIO = 1.45  # 1.45倍速

# 输出尺寸（小红书推荐）
TARGET_WIDTH = 1080   # 宽度
TARGET_HEIGHT = 1920  # 高度（9:16竖屏）
```

---

## 🎯 输出结果

### 视频规格
- 分辨率：1080x1920（9:16竖屏）
- 速度：1.45倍速
- 格式：MP4
- 编码：H.264 + AAC
- 可直接上传小红书

### 文件压缩
- 原始视频：165MB（8分15秒）
- 输出视频：9.6MB（5分42秒）
- 压缩比例：94%

---

## 🔄 完整工作流

```
1. 录制视频 → 保存为 .mp4
2. 转写字幕 → 生成 .srt（用飞书妙记/剪映）
3. 标记片段 → 在SRT中添加 KEEP 标记（可选）
4. 运行剪辑 → python3 xiaohongshu-video-edit.py --video xxx.mp4 --srt xxx.srt
5. 上传小红书 → 使用生成的 -xiaohongshu.mp4 文件
```

---

## 📊 处理示例

### 示例1：基础剪辑

```bash
# 输入
原始视频: Area.mp4 (165MB, 3738x2160, 495秒)

# 命令
python3 xiaohongshu-video-edit.py --video "<素材目录>/source.mp4"

# 输出
Area-xiaohongshu.mp4 (9.6MB, 1080x1920, 342秒)
```

**处理效果**：
- ✅ 时长缩短：495秒 → 342秒（1.45倍速）
- ✅ 尺寸调整：3738x2160 → 1080x1920
- ✅ 文件压缩：165MB → 9.6MB

### 示例2：提取片段+字幕

```bash
# SRT文件内容
1
00:01:00,000 --> 00:01:30,000
这是精彩片段1
KEEP

2
00:03:00,000 --> 00:03:45,000
这是精彩片段2
KEEP

# 命令
python3 xiaohongshu-video-edit.py \
  --video "long-video.mp4" \
  --srt "long-video.srt"

# 输出
只保留两个精彩片段（共75秒）
应用1.45倍速后约52秒
添加字幕
调整为9:16竖屏
```

---

## 🛠️ 编辑SRT文件

### 推荐工具

1. **VS Code**（推荐）
```bash
code "/path/to/subtitle.srt"
```

2. **系统文本编辑**
```bash
open -a TextEdit "/path/to/subtitle.srt"
```

### 快速定位

1. 在视频播放器中记下时间点（如 01:30）
2. 在编辑器中搜索 `00:01:30`
3. 在对应段落下方添加 `KEEP`

---

## 🚨 注意事项

1. **视频格式**：支持所有FFmpeg支持的格式（MP4、MOV、AVI等）
2. **字幕编码**：SRT文件必须是UTF-8编码
3. **KEEP标记**：必须单独一行，区分大小写
4. **临时文件**：处理过程中会创建`.temp`文件夹，完成后自动清理
5. **原文件保留**：不会修改原始视频文件

---

## 📦 依赖工具

- **FFmpeg**：视频处理
- **Python 3**：脚本运行环境

安装命令：
```bash
brew install ffmpeg
```

---

## 🐛 故障排查

### 问题1：KEEP标记不生效
- 检查标记格式（单独一行，大写）
- 确认SRT文件编码为UTF-8

### 问题2：字幕显示异常
- 检查SRT文件格式是否正确
- 确认时间戳格式：`HH:MM:SS,mmm`

### 问题3：视频尺寸不对
- 检查TARGET_WIDTH和TARGET_HEIGHT配置
- 小红书推荐9:16竖屏（1080x1920）

### 问题4：处理时间过长
- 正常情况：8分钟视频需要2-3分钟处理
- 超过10分钟：检查视频文件是否损坏

---

## 🆚 与播客剪辑的区别

| 功能 | 播客剪辑 | 小红书视频剪辑 |
|------|---------|---------------|
| 输入格式 | 音频（MP3） | 视频（MP4） |
| 输出格式 | 音频（MP3） | 视频（MP4） |
| 倍速处理 | 无 | 1.45倍速 |
| 尺寸调整 | 无 | 1080x1920（9:16） |
| 字幕添加 | 无 | 支持 |
| AI审稿 | 支持（Codex） | 暂不支持 |
| 配乐混音 | 支持 | 暂不支持 |
| 标注语法 | DS/DE | KEEP |

---

## 📝 快速命令参考

```bash
# 基础剪辑
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4"

# 添加字幕
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4" \
  --srt "/path/to/subtitle.srt"

# 自定义输出
python3 <旧版Content-OS目录>/xiaohongshu-video-edit.py \
  --video "/path/to/video.mp4" \
  --output "custom-name.mp4"

# 编辑SRT文件
code "/path/to/subtitle.srt"
```

---

## 🎓 最佳实践

1. **先转写字幕**：使用飞书妙记或剪映自动生成SRT
2. **标记精彩片段**：在SRT中用KEEP标记需要保留的部分
3. **预览检查**：剪辑完成后先预览，确认效果
4. **保留原文件**：不要删除原始视频和SRT文件
5. **批量处理**：可以写脚本批量处理多个视频

---

生成时间：2026-05-26
版本：v1.0.0
