---
name: video-auto-edit
description: 播客视频自动剪辑 - 从视频文件到剪辑片段的完整自动化流程
category: podcast
version: 1.0
---

# Skill: 播客视频自动剪辑

## 功能说明

将播客视频文件自动处理为可发布的剪辑片段，完整流程包括：
1. 视频转音频提取
2. 音频转写为文字稿
3. 识别高光片段
4. 生成剪辑决策表
5. 自动执行视频剪辑
6. 导出剪辑片段

## 输入格式

```json
{
  "video_path": "播客视频文件的完整路径",
  "output_dir": "剪辑片段输出目录（可选，默认为视频同目录下的 clips/）",
  "transcription_service": "转写服务类型（whisper/tencent/aliyun，默认 whisper）",
  "min_clip_duration": "最短片段时长（秒，默认 30）",
  "max_clip_duration": "最长片段时长（秒，默认 180）",
  "target_clip_count": "目标片段数量（默认 3-5 个）",
  "quality_preset": "视频质量预设（high/medium/low，默认 high）"
}
```

## 输出格式

```json
{
  "video_info": {
    "original_path": "原始视频路径",
    "duration": "视频总时长（秒）",
    "resolution": "视频分辨率",
    "file_size": "文件大小（MB）"
  },
  "audio_extraction": {
    "audio_path": "提取的音频文件路径",
    "format": "音频格式",
    "duration": "音频时长（秒）"
  },
  "transcription": {
    "transcript_path": "转写文本文件路径",
    "service": "使用的转写服务",
    "word_count": "总字数",
    "confidence": "平均置信度"
  },
  "highlights": [
    {
      "rank": 1,
      "start_time": "开始时间（秒）",
      "end_time": "结束时间（秒）",
      "duration": "片段时长（秒）",
      "content": "片段内容摘要",
      "reason": "选择理由",
      "viral_score": "爆款潜力评分（1-10）"
    }
  ],
  "clips": [
    {
      "clip_id": "片段 ID",
      "output_path": "剪辑后的视频文件路径",
      "start_time": "开始时间（秒）",
      "end_time": "结束时间（秒）",
      "duration": "片段时长（秒）",
      "file_size": "文件大小（MB）",
      "title": "建议标题",
      "description": "建议描述"
    }
  ],
  "summary": {
    "total_clips": "生成的片段总数",
    "total_duration": "所有片段总时长（秒）",
    "processing_time": "处理耗时（秒）",
    "output_directory": "输出目录路径"
  }
}
```

## 处理流程

### 第一步：视频信息提取
- 使用 FFmpeg 获取视频元信息
- 验证视频文件完整性
- 检查视频格式和编码

### 第二步：音频提取
- 使用 FFmpeg 从视频中提取音频
- 转换为适合转写的格式（WAV/MP3）
- 优化音频质量（降噪、音量标准化）

### 第三步：音频转写
- 调用转写服务（Whisper/腾讯云/阿里云）
- 生成带时间戳的文字稿
- 保存转写结果为 JSON 和 SRT 格式

### 第四步：高光识别
- 调用 `highlight-detection` Skill
- 分析转写文本识别精彩片段
- 按爆款潜力排序

### 第五步：剪辑决策
- 调用 `podcast-edl` Skill
- 生成详细的剪辑决策表
- 确定每个片段的起止时间

### 第六步：视频剪辑
- 使用 FFmpeg 执行视频剪辑
- 根据 EDL 切割视频片段
- 应用质量预设和编码参数

### 第七步：后处理
- 为每个片段生成缩略图
- 生成建议标题和描述
- 整理输出文件结构

## 依赖服务

### 必需
- FFmpeg（视频处理）
- Whisper API 或其他转写服务

### 可选
- 腾讯云语音识别
- 阿里云语音识别

## 配置要求

在 `.env` 文件中配置：

```bash
# 转写服务配置
WHISPER_API_KEY=your_whisper_api_key
TENCENT_SECRET_ID=your_tencent_secret_id
TENCENT_SECRET_KEY=your_tencent_secret_key
ALIYUN_ACCESS_KEY_ID=your_aliyun_access_key_id
ALIYUN_ACCESS_KEY_SECRET=your_aliyun_access_key_secret

# FFmpeg 路径（可选，默认使用系统 PATH）
FFMPEG_PATH=/usr/local/bin/ffmpeg
```

## 使用示例

### 基本用法

```bash
python3 content-os.py skill run video-auto-edit --input video-input.json
```

输入文件 `video-input.json`：
```json
{
  "video_path": "<播客素材目录>/episode-001.mp4",
  "output_dir": "<播客素材目录>/clips/episode-001",
  "transcription_service": "whisper",
  "target_clip_count": 4
}
```

### 高级用法

```json
{
  "video_path": "<播客素材目录>/episode-001.mp4",
  "output_dir": "<播客素材目录>/clips/episode-001",
  "transcription_service": "whisper",
  "min_clip_duration": 45,
  "max_clip_duration": 120,
  "target_clip_count": 5,
  "quality_preset": "high"
}
```

## 输出文件结构

```
output_dir/
├── audio/
│   └── extracted_audio.wav          # 提取的音频
├── transcription/
│   ├── transcript.json              # 转写结果（JSON）
│   └── transcript.srt               # 转写结果（SRT 字幕）
├── clips/
│   ├── clip_001_highlight.mp4       # 剪辑片段 1
│   ├── clip_002_highlight.mp4       # 剪辑片段 2
│   ├── clip_003_highlight.mp4       # 剪辑片段 3
│   └── ...
├── thumbnails/
│   ├── clip_001_thumbnail.jpg       # 片段 1 缩略图
│   ├── clip_002_thumbnail.jpg       # 片段 2 缩略图
│   └── ...
├── metadata/
│   ├── highlights.json              # 高光片段分析
│   ├── edl.json                     # 剪辑决策表
│   └── video_info.json              # 视频元信息
└── summary.json                     # 处理总结
```

## 质量预设

### high（高质量）
- 视频编码：H.264 High Profile
- 比特率：8000 kbps
- 音频编码：AAC 320 kbps
- 适用场景：最终发布版本

### medium（中等质量）
- 视频编码：H.264 Main Profile
- 比特率：4000 kbps
- 音频编码：AAC 192 kbps
- 适用场景：预览和审核

### low（低质量）
- 视频编码：H.264 Baseline Profile
- 比特率：2000 kbps
- 音频编码：AAC 128 kbps
- 适用场景：快速测试

## 性能优化

- 支持 GPU 加速（NVIDIA CUDA/Apple Metal）
- 并行处理多个片段
- 智能缓存转写结果
- 增量处理（跳过已完成的步骤）

## 错误处理

- 视频文件损坏：自动尝试修复或报告详细错误
- 转写失败：自动切换备用服务或降级处理
- 磁盘空间不足：提前检查并警告
- FFmpeg 错误：捕获并提供可读的错误信息

## 注意事项

1. **磁盘空间**：确保有足够空间存储临时文件和输出文件（建议至少为原视频大小的 3 倍）
2. **处理时间**：完整流程可能需要较长时间，建议在后台运行
3. **转写成本**：使用云服务转写会产生费用，注意控制成本
4. **版权合规**：确保有权处理和分发视频内容

## 与其他 Skills 的集成

- 依赖 `highlight-detection` 识别高光片段
- 依赖 `podcast-edl` 生成剪辑决策
- 输出可用于 `podcast-publish-copy` 生成发布文案
- 输出可用于 `viral-title-copy` 生成爆款标题

## 未来扩展

- [ ] 自动添加字幕
- [ ] 智能封面生成
- [ ] 背景音乐添加
- [ ] 转场效果
- [ ] 多机位自动切换
- [ ] AI 语音增强
- [ ] 自动发布到平台
