# 2026-11-13 剪辑流程验收

## 运行条件与结果

- 本地旁白用 macOS 中文语音合成，画面用三段模拟界面、证据截图和 HTML 卡片。原素材夹另含参考资料。测试采用 NIA 公众号的冷白、冷蓝和深色字基线，结合小红书“以具体证据支持判断”的表达取向。个人风格分数留空。
- whisper.cpp（large-v3-turbo）在 CPU 上实际转写。中文测试识别出结果、操作和指标三个语段。切换到第三段前的时间点为 6.60 秒，中文多字节 token 在解码前合并。用 whisper.cpp 的 JFK 测试录音另跑一遍，命中 OpenAI Whisper 上游测试中的三个英文短语断言。单项回归通过，中文泛化准确率和词级对齐精度待测。
- 同一口播导出三个固定策略版本和一个自动混剪版，均为 10.167 秒。自动版使用证据截图、模拟录屏、HTML 三种画面。第一次取帧发现“点击导出”处仍是导出前界面，给操作类镜头指定 3.5 秒源偏移后重渲，逐段取帧复核。可编辑字幕轨和 SRT 随 MP4 导出。
- 自动版逐帧总数、画幅、视频编码、像素格式、SAR、帧率、AAC、采样率、双声道、音轨时长、完整解码、可听峰值均通过，未检出连续 0.45 秒以上黑屏。主观节奏、手机实际观看和字幕遮挡仍需看完整片。
- TimelineBench 1.0.0 的 Breathex UGC 任务公开了四项交付测试。用本系统另产一条 45 秒、1080×1920、25fps 的合成规格片。运行作者的 test_outputs.py，唯一修改是成片路径，四项全部通过。测试文件取自作者发布包，对该 ZIP 条目校验 CRC；原文件 SHA-256 为 a61012f1106f8b519e51a51f71c7d95fab2dbe1c4046ed39eff8fdf2343d1636。完整包网络下载超时。规格片含循环测试音频、静态图，仅用于检测交付格式。官方片源需要项目方授权，未运行该任务的内容约束、专业参考片对比、评委质量评分及其余 55 个任务。
- 本地回归覆盖参考素材隔离、脚本提纲、缺画面、无效切点、本人评分对选择的影响、Fable 无凭证和响应契约、渠道隔离/重导、整批回滚及 ChatCut 源文件匹配。命令为 `PYTHONPATH=src python3 -m unittest discover -s tests -p test_video_editing_os.py -v`。
- ChatCut 实际读取已连接账户的项目和媒体，用真实 assetId 与 timelineId 提交 validateOnly 时间线插片验证，服务接受。新样片输出可导入素材的哈希与逐帧位置；完整云工程写入、字幕编辑和云端导出待制作时验证。
- 使用合成帖子登记绑定真实导出哈希，小红书 24h 模拟累计数 24 / 400，重复导入得到一条快照，生产查询为零条。自动发布、平台在线分析 API、真实曝光与增长效果均待验证。报表可接受规范化的导出 CSV，24h、72h、168h 需各自的观测。
- 业主明确延期创建剪辑分身。Fable 5.2 官方接口已适配，使用模拟响应验证消息结构与应答模型严格匹配。该账户的第三方网关携带现有密钥的测试被自动审批拒绝，独立官方账户凭证缺失。没有 Fable 推理调用或模型评分；本次本地 ASR 和渲染无按次 API 费用。制作效率和付费模型成本没有可比业务样本。

## 复核来源

- [TimelineBench 任务、片源和评分边界](https://timelinebench.tensortest.com/docs)
- [选定 UGC 任务及交付规格](https://timelinebench.tensortest.com/tasks/breathex-nose-patches-ugc)
- [官方验收包](https://timelinebench.tensortest.com/code)
- [JFK 源录音](https://github.com/ggml-org/whisper.cpp/blob/master/samples/jfk.wav)
- [Whisper 上游短语断言](https://github.com/openai/whisper/blob/main/tests/test_transcribe.py)
- [Fable 5.2 官方模型](https://platform.claude.com/docs/en/models/fable-5-2/overview)
