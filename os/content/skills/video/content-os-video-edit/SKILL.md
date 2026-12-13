---
name: content-os-video-edit
description: Content OS 视频阶段统一入口，承接口播、AI 教学与独立生活 Vlog，支持素材库、逐段剪辑、成片 QA、本人评分，以及剪映、ChatCut 和 Concat 可编辑交接。
---

# Content OS 视频制作

先按本次成片的观众分流。专业片围绕问题、真实演示和证据；生活 Vlog 单独编排，可拍工作状态、穿搭、运动和咖啡，保持各自的素材与反馈。

## 素材库与逐段剪辑

需要参考拆解、素材分流、逐段选镜、多个方案、FFmpeg 成片、ChatCut 交接或评分回收时，读取当前安装的 `nia-video-editing-os/SKILL.md`。本入口直接转交相同实现：

```bash
python3 SKILL/scripts/run.py video --help
python3 SKILL/scripts/run.py video library-search --scene 工作 --line vlog --workspace /素材根目录
python3 SKILL/scripts/run.py video library-prepare /选段.json /制作/inbox --workspace /素材根目录
python3 SKILL/scripts/run.py video --db /个人数据/feedback.sqlite3 run /制作/inbox /制作/cut --cache /制作/cache
```

专业片仍使用口播、实际录屏、HTML 与逐段稿；Vlog 使用确认来源的真实原片与源时间选段。资料与练习片保留各自身份，本人评分为空时保持未知。素材库、ChatCut、发布交接和反馈的具体格式由 `nia-video-editing-os` 维护。

从已有 Content OS 内容记录的视频阶段进入时，使用本版本的已审脚本与画面。导出 QA 通过后，把最终 MP4 交到该版本 `video/render.mp4`；在 `video/edit-project.md` 记录编辑器或本地工程路径、素材清单、plan/qa 文件与已核验的时间线 ID。再按该记录的 `verify-production --stage video` 流程登记实际结果。FFmpeg 本地工程也记录可编辑的计划、选段和独立音轨；不编造云端项目 ID。技术通过不自动代表审美、品牌审核或已发布。

生活 Vlog 可以从独立素材项目进入上述命令，不套用 AI 教学的实验、HTML 或专业口播要求。用户要求剪映原生草稿时按下节操作。

## Concat 本地工程

需要免费开源桌面编辑器或 Concat 工程时，读取 `nia-video-editing-os/references/concat.md`，从本入口运行 `video concat-doctor`、`video concat-prepare` 和 `video concat-render`。复用已审选段、独立音轨与专业片字幕，导出后继续同一套 QA 和分发。原生导出状态以本次回执为准；准备包和模拟测试不表示本机已经接通。

## 剪映原生草稿

先读 [口播与 AI 教学视频 SOP](references/sop.md)。本入口接入作者的
`yichen-jianying-edit`，保留它的时间映射、草稿校验和原生导出流程。

## 找到本机入口

以本文件所在目录为 `SKILL`，运行：

```bash
python3 SKILL/scripts/run.py paths
python3 SKILL/scripts/run.py doctor
```

`paths` 返回 Content OS 核心目录及配套上游 `SKILL.md`；读该文件后执行对应操作。
已安装版通过真实文件路径自动定位，无需用户配置 shell。非标准布局可用
`JIANYING_HEADLESS_ROOT` 指定核心项目绝对路径；来源与固定版本记录在 Content OS 的
`config/jianying-headless.lock.json`。

## 从用户目标推进

- 复用本次明确给出的素材、时长、比例和剪辑力度。未指定时保留原速和原画幅，
  清明显重复与空白，保留完整表达，字幕可编辑，BGM 默认不加；先说明采用的默认值。
  用户说“全程托管”即允许这些常规编辑选择，不能在每一步重复询问。
- 区分原片时间与成片时间。所有剪口、字幕和录屏安排以同一份编译计划为准，
  不手工分别估算时间轴。含糊删减使用 CHECK 并集中说明影响。
- 默认交付可编辑草稿；用户要求完整视频、成片或 MP4 时继续原生导出。
  录屏和素材生成仅在本次任务需要时启用。真实产品演示来自实际录屏，生成画面用于解释。
- 每次作品写入素材项目的 `work/<project-id>/`。原片、历史草稿与其他项目保持原样。
  输出附状态记录，区分计划、草稿校验、原生播放/保存/重开和导出检查。
- 现有 Content OS 的 `skill run` 是文本生成执行器，不能据此宣称视频已完成。
  实际文件操作走本入口和上游脚本；平台发布仍是后续独立动作。

## 运行边界

`doctor` 失败时保留可完成的脚本、素材表与剪辑计划，报告具体依赖。不要放宽上游
固定哈希。`publish` 仅登记本机剪映首页，须先让用户保存并退出剪映；不强制关闭。
转写优先使用已有同源逐词稿；付费 ASR 沿用本次授权，不自动开户或重复提交。

原创上游代码采用个人学习和非商业许可，见上游 `LICENSE`；商业使用需要作者书面授权。


## 模型调用

内容判断、稿件、脚本、视觉方案和返修走 Content OS 的 `scripts/run_fable.py`，以 `claude-fable-5-2` 回执确认实际运行。渲染、转写、试听和发布交接使用对应工具，记录实际完成范围。
