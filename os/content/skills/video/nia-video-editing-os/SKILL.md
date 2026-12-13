---
name: nia-video-editing-os
description: NIA 视频素材收件箱、逐段混剪、三方案对比、本人偏好评分、成片验收和渠道反馈。适用于 Nia 提供生活 Vlog、口播、图解、演示素材或发布后数据时。
---

从本目录运行 `python3 scripts/run.py --help`。直接从 Git 检出使用或把本目录软链接到技能目录。Python 3.8+、FFmpeg、ffprobe 为基本依赖。HTML 需要 Playwright 与 Chromium；可通过 `NIA_CHROMIUM` 指定 Chromium 可执行文件。已有逐段稿可跳过 Whisper。无逐段稿时使用 whisper.cpp 的 `whisper-cli`、本机 TransSub 或 `WHISPER_BIN`，模型由 `WHISPER_MODEL` 指定，默认读取本机 Whisper 缓存。

## 先按本次成片的观众分流

AI 专业讲解服务想弄懂一个问题的观众，素材用专业口播、演示与证据。生活 Vlog 独立选题、编排、导出，服务想看穿搭、运动或工作日节奏的观众。工位既可能出现在教学也可能出现在 Vlog，按这段画面需要交代什么来分。两条线分别收集反馈，比较发布效果时各用自己的同类主题组。

## 先查已有作品与素材

已有研究和素材登记在 [可检索目录](references/library.json)，范围与验证程度见 [素材盘点](references/library-audit.md)。用 `python3 scripts/library.py --scene 工作 --kind reference` 查对应作品，用 `--kind recipe` 取得开头、中段和结尾的候选剪法。用 `--scene 咖啡 --usable --workspace 本次工作区` 查来源、使用条件与哈希均已登记的本地实拍或声音，返回原片选段理由及时间。个人原片仍从本次素材夹读取；目录里的练习素材保留拍摄者信息。条目的 review 表示看过哪些证据，owner_score 为空时个人喜好待确认。ChatCut 公共资源要按具体 ID 再查当前可用性与用法，render_review 为 pending 的候选需在片中预览。

可直接从主入口调用 `library-search`、`library-ingest`、`library-prepare`、`library-gallery` 与 `library-ratings`。按 [素材库工作流](references/library-workflow.md) 将检索到的真实选段生成标准素材夹，再接 `run`、成片 QA 和 ChatCut。画廊提供可播放素材、首中尾分镜与按场景打分，导入后的偏好只用于同一内容线和场景的排序。参考资料与生成的练习成片不作为原片输入。入库会完整解码并记录哈希；公开库文件保留作者与使用条件，本人素材使用独立的本地目录。

完成一次作品研究或试剪后，把具体源链接、观察到的段落、适用场景和试剪结果写回目录。本人反馈记录到对应方案或切点。暂存文件与公开研究画面按其来源保留用途，变体文件按内容哈希识别。已知来源缺失、精确切点和完整原声仍待检查时，在条目里留存限制。

## 日常 Vlog

收到探店、旅行、一天生活或其他 Vlog 制作请求时，先看原片内容与指定参考作品，采用实拍选段流程。原片待补时可拆解公开作品，公开授权练习片须注明拍摄者。技术测试图卡仅用于检查导出。对每个候选镜头核对人物、动作开始和结束、景别、视线及原声。按内容决定跟人、跟动作或在同一机位停留，在可看的实拍版本上收集 Nia 的打分。用真实发布回执与同主题的后台数据继续校验。

按这条生活片自身的题目，选一个能看见的变化。工作可以是一天的主要场景，镜头交代专注、忙碌、光线变化或收工。穿搭、运动、咖啡只取与这期有关的片刻，私生活的具体经过由本人决定是否呈现。先定开头给谁看、中段每个场景推进什么、最后要看到什么，再到原片上找动作和切点。对不同版本可以只换开头或结尾，保持其他条件一致，让本人能指出喜欢哪种处理。

[按场景选开头、中段和结尾，含九条生活与剪辑参考](references/vlog-scene-direction.md) · [实拍素材、逐镜选段、三种剪法与作品依据](references/vlog-editing.md)

## 口播与演示

专业片围绕问题、证据和判断来选镜。可参考 Simone Giertz 把样件拿到镜头前展示结构，也可参考 Tina Huang 在讲者和实操界面之间换景。[折叠衣架](https://www.youtube.com/watch?v=vREokZa4dNU) · [个人 AI 工作流](https://www.youtube.com/watch?v=gdrPkpXuNks)

用独立素材文件夹，参考视频放在“参考”或“reference”目录。输出、缓存和反馈库放在素材夹外。按角色检查 plan.json。一个叙事音轨可以由口播视频或音频提供。有多个含声视频时，用 roles 指定主讲和演示。视频画面用途由类型、命名、标注和文本规则推断。对含糊的录屏选点用 offsets 明确时刻。脚本单独输入会给出拍摄提纲，缺图像或解说时返回待补项。

可选文件 `brief.json` 范例。size 是输出像素，fps 是每秒帧数，start 和 offsets 是各自素材上的秒数。segments 可全部省略，自动转写保留原始音轨，只切画面。

```json
{
  "channel":"xiaohongshu", "goal":"观众可以复现导出操作", "language":"zh",
  "size":[1080,1440], "fps":30,
  "roles":{"主讲.mov":"voice","界面.mov":"screen"},
  "tags":{"验收页.html":["检查"]},
  "segments":[{"start":0,"text":"先看结果"},{"start":4.2,"text":"点击导出","offsets":{"界面.mov":12.4}}]
}
```

```sh
python3 scripts/run.py --db feedback.sqlite3 run inbox cut-v1 --cache cache --cohort ai-tutorial
```

逐段决策保存在 plan.json。三个候选为 speaker（讲述和证据）、walkthrough（实操）、illustrated（图解）。用 `--strategy` 导出指定方案。auto 通过 Fable 结合渠道评分和段落用途选剪法。HTML 支持静态和 CSS/Web Animations 时间采样，JS 驱动的交互演示应先录为视频。字幕有可编辑 SRT 和 MP4 软字幕轨。修改切点、源文件或策略后输出到新目录，未变的非 HTML 片段可以从缓存重用。

## 风格评审和模型

借用 NIA 的冷静、清楚、重证据的表达。公众号视觉基线见仓库 legacy/scattered-sources/content-os/NIA_STYLE_COMPLETE.md，小红书最新本机品牌规范优先。先看开头是否给出值得继续看的结果，再看每一处操作是否可复现、结论是否有证据。配色和花字随题材选择。三个候选可能因素材有限出现相同镜头，应标明。本人适配度 1 到 5，未填写保持未知。导入打分页导出的 JSON 或逐项登记。

```sh
python3 scripts/run.py --db feedback.sqlite3 import-ratings nia-edit-ratings.json
python3 scripts/run.py --db feedback.sqlite3 rate xiaohongshu illustrated 4 --note '示例，按本人意见填写'
```

Content OS 的视频新决策默认调用 `run_fable.py`，由已配置的 Claude CLI 使用 Fable 5.2。`--strategy fable` 显式调用同一入口。口播发送候选、段落说明和可比观测，Vlog 从已有选段中挑选。保留实际回执、预测口径与理由。明确指定已经审阅的剪法可用于重导出。

## 成片、可编辑交接与渠道反馈

开始剪辑前读取[按账号剪辑、分发与归因](references/multi-platform.md)，按内容线、选定账号和版式确定交付。专业工具演示可以先给实测结果，再跟一件事走完整个流程，把人工决策和最终回执剪进去。将本人的录屏或截图写入对应 segments 的 visual，精确操作时刻用 offsets。生活号继续用实拍选段。交付时海外账号可选 Postiz；小红书、抖音、B站、视频号可生成麦田发布工程。每个账号在同一批次只选一个发布入口。

打开 preview.mp4 检查实操时刻、字幕、节奏与内容。qa.json 记录解码、帧数、尺寸、音轨、持续黑屏和每段取帧；人工审美保持待本人评审。需要剪映原生工程时走已安装的 content-os-video-edit 入口。

需要 Concat 本地可编辑工程时，按 [Concat 接入与验收](references/concat.md) 执行 `concat-doctor`、`concat-prepare`、`concat-render`。保留原片源时间、取景和独立音轨；保存重开读回后才导出，真实 MP4 仍通过同一套 QA。接入不替代选题和剪法判断，不自动调用配音或声音克隆。

ChatCut 需要真实 projectId、timelineId 和导入后的 assetId。按 chatcut.json 导入原素材，HTML 使用该段渲染文件。项目画幅及 fps 与清单保持一致。把“文件 SHA-256 → assetId”存入 ids.json。运行 `chatcut cut-v1 ids.json PROJECT TIMELINE` 取得 edit_item 参数，先加 validateOnly=true 验证，再按制作请求写入新时间线。失联重试沿用同一 idempotencyKey。字幕和字幕样式另用字幕工具。登记云端工程完成需读回实际时间线。

发布动作在相应平台执行。拿到真实帖子 ID 后绑定本次导出哈希，再导入后台导出整理的 UTF-8 CSV。每行有 channel、post_id、observed_at 和累计原始数。Instagram 视频按本人后台同一统计范围的 saved_count / total_views_count，后者含重播；区分自然流量、投流与跨发范围。小红书为 saves/views，抖音及 B 站为 completions/views，X 为 link_clicks/impressions。同一批导入全成或全退，同一时点重导更新快照。缺少可比曝光口径时单独建 cohort。窗口是目标时长前后 1 小时，零分母或无预测时保留空值。测试发布必须加 --fixture。反馈不触发自动发布或改权重。

```sh
python3 scripts/run.py --db feedback.sqlite3 register-post cut-v1 --post POST_ID --published 2026-11-13T12:00:00+08:00 --cohort ai-tutorial
python3 scripts/run.py --db feedback.sqlite3 import-metrics export.csv
python3 scripts/run.py --db feedback.sqlite3 report xiaohongshu ai-tutorial --hours 24
```

对 72 小时和 7 天快照分别指定 72、168。只有数据能区分人群、主题、时段和曝光差异时，才把策略观察升级为编辑规则。

[首轮测试的输入、结果和待验证项](references/acceptance.md)


## 模型调用

内容判断、稿件、脚本、视觉方案和返修走 Content OS 的 `scripts/run_fable.py`，以 `claude-fable-5-2` 回执确认实际运行。渲染、转写、试听和发布交接使用对应工具，记录实际完成范围。
