# Concat 接入 Content OS

核验日期：2026-11-20；接口固定为官方 v0.2.12。它是 Content OS 的可选本地编辑后端，接收已有选段，保存原生可编辑工程并导出。账号定位、参考研究、本人评分和反馈继续由 Content OS 负责。生活 Vlog 与 AI 专业片分别制作；工作镜头的隐私边界保持原有规则。

## 执行

以下 `SKILL` 指当前 `content-os-video-edit` 目录。先完成现有 `video run` 选段和基础成片检查，取得包含 `plan.json`、`qa.json`、`preview.mp4` 的制作目录。首次桥接复用该目录，需先有 FFmpeg 导出；目前不是跳过基础成片的原片直剪入口。

```sh
python3 SKILL/scripts/run.py video concat-doctor /制作/concat-check --binary /实际安装的/concat
python3 SKILL/scripts/run.py video concat-prepare /制作/cut-v1 /制作/concat-package-v1
python3 SKILL/scripts/run.py video concat-render /制作/concat-package-v1 /制作/concat-render-v1 --binary /实际安装的/concat
```

所有输出目录必须是新的；不覆写已有工程。可用 `NIA_CONCAT_BIN` 指定本机可执行文件。支持桌面 `concat --mcp headless`，不修改常驻 MCP 配置、不关闭现有编辑器。运行时查询工具和真实版本，缺工具、版本不符或工程锁冲突就退出。后续升级须核验接口并实测后更新版本约束。

`concat-prepare` 不启动 Concat：校验输入成片/计划绑定、媒体哈希和时长，复制源素材为独立素材包。Vlog 保留源入出点、取景、原声与每个声音片段；专业片复用原片/图片和已渲染 HTML 片段、独立讲解音轨、SRT 字幕。音量由 dB 转为线性增益。已有 Whisper 转写直接复用，不重复转写或自动启用声音克隆。

`concat-render` 才实际调用 Concat：动态取得素材、轨道和片段 ID，逐段裁切并定位；保存、关闭、重开，再读回核对源入点、片长、位置、音量、画幅与字幕。收到导出任务 ID 只表示开始，需等任务完成并检查真实文件。超时取消该次导出，不盲目重试编辑动作。

## 交付和回收

- `project/`：原生工程；继续编辑时保留素材包的 `media/`，工程引用该目录。
- `preview.mp4`、`plan.json`、`qa.json`：沿用现有导出哈希、帧数、音频、解码和黑屏检查。
- `concat-receipt.json`：真实版本、ID、保存重开及导出状态；`concat-project-readback.json` 保存读回证据。
- `concat-rpc.jsonl`、`concat-stderr.log`、`concat-export.json`：本次联调证据，包含本机路径，留在本地。
- `edit-project.md`：工程与素材包位置。按 Content OS 内容记录要求，把验收后的成片交到该记录 `video/render.mp4` 并登记工程。

成功的输出目录可直接接 `postiz-upload`、`register-post` 和现有分渠道反馈；这些是后续独立动作，不因 Concat 导出自动发布。技术 QA 不等于审美验收。需观看开头、中段与结尾，检查动作切点、取景、中文字体和听感；本人偏好为空时保持待确认。

## 当前验证范围

已实现源素材打包、MCP 传输、独立画面/音轨、专业片字幕、保存重开核验、原生导出等待、失败回执和现有 QA 衔接。本次全套 51 项测试通过，其中 12 项为新增 Concat 检查；模拟协议测试用于验证控制流和错误处理，不作为 Concat 成片证据。已有 18 秒真实练习片已通过统一入口生成素材包（四段画面、一条配乐，`native_execution=not_run`）。

仓库验证命令：`PYTHONPATH=src python3 -m unittest discover -s tests -v`。其中导出 QA 集成检查使用明确标记的独立 FFmpeg 测试片，其他测试覆盖素材改变、越界、失败、协议超时及工程读回不一致。

本机官方安装包下载不完整，另两次直连分别失败于 HTTP/2 传输和连接超时，因此目前没有 Concat 原生导出通过的证据。安装包大小应为 84,836,722 字节；官方 macOS ARM64 v0.2.12 包 SHA-256 为 `91cfb542d8df619e8359d11a038fa3a0592231b8968f470e8aa2f7aafa3d13db`。只运行完整、校验匹配的官方安装文件；不把残片或模拟客户端当作安装成功。

首个原生验收用已有 18 秒工作练习片：四段原片和一段 -18 dB 独立配乐，核对 4/16/27/51 秒源入点、125/100/125/100 帧以及声音 25 秒源入点；再验收专业字幕、竖屏取景和中文字体。取景映射依据上游 contain-fit 定义，但仍需实际画面复核。4K、效果/转场、关键帧、节拍功能、自动配音、克隆和移动端未纳入本轮自动适配，不能据官方功能清单宣称这些已在 Content OS 跑通。

## 官方依据

- [v0.2.12 发布](https://github.com/jub0t/Concat/releases/tag/v0.2.12)：桌面包及移动 APK/IPA；移动版不提供 MCP。
- [MCP](https://concatenate.pages.dev/docs/transports/mcp/) 和 [开发入口](https://concatenate.pages.dev/docs/)：桌面内置 MCP；独立 CLI/gRPC 需源码构建；`CONCAT_MCP_ROOTS` 限定工作目录。
- [接口定义](https://github.com/jub0t/Concat/blob/v0.2.12/src/crates/concat-mcp/src/tools.rs)、[读回结构](https://github.com/jub0t/Concat/blob/v0.2.12/src/crates/concat-mcp/src/summary.rs)、[时间线与取景](https://github.com/jub0t/Concat/blob/v0.2.12/src/crates/concat-project/src/model.rs)：入出点以秒表示、音量为线性增益、默认画面 contain-fit。
- [产品说明](https://concat.standalones.org/) 与 [模型包](https://github.com/jub0t/Concat/releases/tag/models-v1)：离线字幕/语音先需下载模型，模型能力与偏好评分分身是不同功能。
- [许可证](https://github.com/jub0t/Concat/blob/v0.2.12/LICENSING.md)：AGPL-3.0-or-later，另有商业许可。本适配仅调用外部接口，不捆绑其源码、二进制或模型。
