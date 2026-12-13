# 音乐轮换与 MiniMax 当期口播资产

## 存储边界

大体积音频不进入 Nia OS Git 仓库。音频统一保存在：

`<本机播客素材目录>/通用播客素材/音乐库/`

推荐目录：

```text
音乐库/
├── tracks/                 # 获得许可的纯音乐原文件
├── previews/               # 试听片段，可选
├── licenses/               # 授权页面 PDF、购买凭证或许可证文本
├── catalog.json            # 曲目标签、cue point 和使用历史
└── retired/                # 不再用于新单集的音乐
```

仓库中的 `assets/music-library-catalog.json` 是 catalog 模板。首次挂载 D 盘后复制到音乐库根目录，再维护真实曲目；仓库只保留结构，不保留第三方音乐或授权凭证。

## 找音乐的顺序

1. 优先选择明确覆盖 podcast、RSS 分发、商业化和跨平台发布的付费曲库，并保存当期有效的许可证明。
2. 使用开放授权音乐时，逐曲核对许可证，不以“免版税”“无版权”搜索词代替授权。需要署名时把署名写入 Show Notes 固定区。
3. YouTube Audio Library 只在授权条款明确覆盖实际发布渠道时使用；YouTube 官方仅对其平台内的 copyright-safe 状态作明确保证，不把这一点自动外推到 RSS 播客。
4. 不使用来源不明的网盘、短视频提取音频、流行歌曲截取或无法保存授权快照的音乐。
5. 正式成片必须使用已经完整创作和发行的音乐资产，并截取其编曲真正展开的高光段；程序合成音、测试音和占位 pad 只能用于管线测试，不得作为交付版配乐。

下载一首候选后先做人工试听和授权检查，再进入 active 状态。不得让自动化自行下载并直接发布未经审核的音乐。

## 场景标签

每首音乐可以有多个标签，选择时综合嘉宾和议题，不按职业机械套模板：

- `young-light`：年轻同龄人、校园、生活实验；轻快、灵动、不过度幼态。
- `research-academic`：科研、论文、技术机制；克制、清晰、有空间，不使用“宏大纪录片”式压迫配乐。
- `founder-builder`：创业者、产品、增长和不确定性；有推进感，但避免俗套企业宣传音乐。
- `corporate-career`：大厂、职业选择、组织与工作方法；现代、稳健、节奏明确。
- `reflective-heavy`：失败、关系、焦虑、伦理与代价；温暖或留白，不通过悲情音乐操纵情绪。
- `neutral-brand`：跨类型备用；保持 The Z Prompt 的现代、好奇和可信。

二级标签至少包括 mood、energy（1—5）、BPM、主要乐器、声音密度、是否适合垫人声。只使用 `vocals=false` 的曲目；若存在无法去除的人声采样，视为有人声。

## 选曲与轮换

1. 先从最终转写提炼本期主情绪和次情绪，再匹配场景标签。
2. 片头和片尾可以使用同一首，也可以分别选择；同一首时可以使用不同 cue point。
3. 每 3 期主动复核一次音乐选择；同一首默认最多连续使用 3 期。匹配度明显更高时可以延续，但要在 catalog 记录理由。
4. 不为了“每期都不同”牺牲节目识别。保留相近的声音质地、响度和片头进入方式。
5. 每次发布后把 episode、date、intro/outro、cue point 写入 usage，防止无意识重复。

## 高光与 cue point

catalog 为每首曲目保存 `intro_cue_seconds` 和 `outro_cue_seconds`。cue point 选择满足：

- 前 1 秒没有突兀鼓点或人声采样。
- 8—20 秒内存在可感知但不抢口播的推进。
- 频段不遮挡 Nia 的主要人声区域；必要时降低音量，而不是把音乐剪得只剩低频。
- 片尾 cue point 后至少有“口播时长＋5秒”的可用音乐；不足时允许循环，但循环点必须人工试听无跳变。
- 不默认从 `00:00` 开始。结合波形、节拍和人工试听寻找主旋律、鼓组或和声已经展开的段落，再分别设置片头和片尾 cue point。

剪辑器通过 `--intro-music-start`、`--outro-music-start` 使用 cue point，通过 `--intro-music`、`--outro-music` 独立替换曲目。

## 片尾固定行为

- 片尾音乐在口播开始时淡入。
- 口播结束后继续播放 5 秒。
- 这 5 秒同时作为渐弱区间，最后自然降至静音。
- 最后一个字与纯音乐尾声之间不得有硬切；音乐循环、淡入和淡出点必须抽听。

## MiniMax 文字确认与一次生成

默认主播音色登记在 `assets/voice-profiles.json`。当前默认 profile 为 `nia-native`，显示名称为“nia原生”。私人音色 ID 通过 `MINIMAX_VOICE_ID` 载入；API key 仍只能通过 `MINIMAX_API_KEY` 安全环境变量读取。

使用 `scripts/generate_minimax_episode_voice.py`：

1. 把当期片头、片尾分别保存为 UTF-8 文本文件。
2. 运行 `prepare` 创建 draft manifest。此时不得调用 API。
3. 把两段文字交给用户检查。只有用户明确回复确认后，运行 `approve`；用户提出修改则重新 prepare，旧批准自动失效。
4. 运行 `generate`。API key 从 `MINIMAX_API_KEY` 读取；固定音色 ID 优先使用当期显式指定的 `MINIMAX_VOICE_ID`，默认值来自 `assets/voice-profiles.json`。API key 不得写入仓库、manifest、命令输出或聊天内容。
5. manifest 保存已批准脚本的 SHA-256 和生成路径。相同哈希且音频存在时，脚本返回 `reused`，不调用 API。
6. 后续只改正文、高光、删除区间、片头片尾音乐、cue point、响度或尾声时长，直接复用这两个 MP3。
7. 只有用户明确修改片头/片尾文字并再次确认，才创建新哈希并重新生成。

默认语速为 `1.4`。若历史口播资产已按其他速度生成，优先在本地无变调加速后复用，不因速度调整再次消耗 API。

推荐命名：

- `voice-script-manifest-vN.json`
- `episode-intro-{hash12}.mp3`
- `episode-outro-{hash12}.mp3`

MiniMax 输出先作为独立口播资产保存，再交给渲染脚本转换成最终 44.1 kHz、双声道节目音频。API 返回文件不可只保留临时 URL。
