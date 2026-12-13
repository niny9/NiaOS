# Content OS：口播与 AI 教学视频 SOP

来源：[小晚不在的分享](https://x.com/bbkirstry/status/2104030018544566539)、
[逸尘的 Jianying Headless](https://github.com/mcncarl/jianying-headless)。
以下是根据作者公开 skill 与操作文档整理的 Content OS 接入流程，含本地工作流补充；
不是对分享视频的逐字转录。版本、原始链接和安装来源见 `jianying-headless.lock.json`。

## 一句话开始

```text
用 Content OS 自动剪辑 /绝对路径/口播.mp4：做成约 3 分钟的 AI 教学视频，
删掉明显口误、重说和无意义停顿，保留操作步骤与结论；保持原速，9:16，
加中文字幕。把 /绝对路径/演示录屏.mp4 对应片段叠进讲解；缺少的解释画面
按需生成。请全程托管，交付可编辑剪映草稿和 MP4，含糊删减集中列给我。
```

如果只要草稿，将最后一句改为“交付可编辑剪映草稿”。口播原片、已有字幕/
逐词稿和录屏是输入；录屏、图片、图解、BGM 均按需使用，不要求每次凑齐。

## 1. 建项目与盘素材

在本次素材目录建立 `work/<project-id>/`，保留 `brief.md`、素材清单、
转写缓存、`edit-plan.json`、编译结果、草稿构建、验收和版本化输出。
用 ffprobe 读取真实时长、帧率、分辨率、旋转信息和音轨，记录 SHA-256。
素材清单标记每份文件的用途：口播主轨、产品演示、解释插图、音乐或音效。

先执行 `run.py paths` 定位上游，读取其 SKILL，再执行 `run.py doctor`。
首次安装或换机需要 `run.py setup-codec` 构建桥接；精确版本、签名或 hash
失败时停止原生操作，不以修改校验参数解决。若沙箱中 codesign 报错而系统
只读校验正常，可按环境权限在沙箱外运行原命令，不修改应用。

## 2. 转写与删留

优先复用同一素材 hash 的逐词转写。有 SRT 时可用于语义审稿，但精细切口仍需
逐词边界或波形/试听证据。ASR 是可选依赖，独立安装转写执行器并确认其接口后才使用
`asr_once.py`；其环境变量为 `YICHEN_ASR_EXECUTOR`，不能直接把不兼容的 Whisper
或 Video Use 脚本路径填进去。付费调用需要本次授权。

按上游 `references/editing-and-qc.md` 将语段标记为 KEEP / DELETE / CHECK：
保留教程步骤、因果、限定语和数字，删除明确重说、未完成的废句与无意义空白。
记录具体时间和原因；先语义后气口，不按“然后、就是”等词表一刀切。
有疑义集中提问，其余准备继续。没有给速度时用 1.0，不继承旧流程的固定 1.45。

## 3. 编译统一时间轴

按照上游 `references/plan-format.md` 生成 `jianying-edit-plan/v1`，所有输入
时间都是原片秒数。填写实测 hash、时长、fps、速度、发音保护区、字幕和删留理由。
`settings_confirmed` 依据本次指令与授权填写，CHECK 未解决不能伪装为已解决。

以下 `RUN` 为本入口的 `scripts/run.py`，`WORK` 为本次项目绝对路径：

```bash
python3 RUN plan compile --plan WORK/edit-plan.json --out WORK/compiled-v1
python3 RUN plan render-audio --plan WORK/compiled-v1/compiled.json --out WORK/voice-v1.wav --work WORK/audio-v1
python3 RUN from-compiled --compiled WORK/compiled-v1/compiled.json --name 本次视频标题 --out WORK/headless-plan-v1.json
```

字幕、录屏与素材位置都使用编译后的成片时间。先检查剪后音频的词尾、切口与逻辑，
不要把转写文字通顺当成声音验收。只有具体问题才重跑相关段；旧版文件保留。

## 4. 叠加录屏与生成素材（按需）

把转换后的计划扩展为多轨 `jy14-headless-plan/v1`，格式以作者
`references/headless-macos.md` 为准。主轨保持连续；后续 video 轨放录屏、图解或
画中画，text 轨放字幕与步骤标题。补充轨道必须落在主轨时长内。

- 实际操作演示使用用户提供或本次真实录制的画面，截取与口播同步的步骤。
  录屏自带音轨若无用途设为静音，避免和口播打架。界面文字需在手机尺寸下可读。
- 在 `visual-plan.md` 记录成片起止时间、口播句子、素材文件、画面作用。
  缺的解释插图可用已有 imagegen；动态文字/图解按需用 Remotion 或其他已安装能力，
  生成结果落成本地文件后再入轨。产品真实界面与生成的概念示意分清。
- 字幕避开脸和操作按钮，产品名、代码、数字结合画面校正。图片、字体、音乐
  记录来源；不自动添加 BGM、在线模板或未安装的收费特效。

## 5. 构建、登记与验收

```bash
python3 RUN build --plan WORK/headless-plan-v1.json --out WORK/build-v1
python3 RUN verify-build --build WORK/build-v1
```

确认用户已保存工作并完全退出剪映后，登记本机首页：

```bash
python3 RUN publish --build WORK/build-v1 --audit WORK/publish-v1
```

打开草稿检查画幅、字幕、录屏可读性、音量、切口与首尾；保存、退出、冷重开。
再次保存并退出后，执行结构回读：

```bash
python3 RUN verify --build WORK/build-v1 --report WORK/after-native-save-v1.json
```

检查失败保留现场并报告具体原因，不强制结束剪映。原生 UI 不可用时可以交付离线
产物，但须标注未完成播放/保存/重开验证。

## 6. 导出与归档

用户要求成片时才执行：

```bash
python3 RUN export --build WORK/build-v1 --out WORK/export-v1
```

成片为 `WORK/export-v1/render.mp4`。输出目录须是新目录。
若用户在剪映中手动改过，旧冻结快照不会自动更新，不能把旧快照导出冒充新版本。
检查实际画面/声音、时长、字幕同步与首尾；记录检查证据及尚未完成的项目。

把项目目录、最终版本、标题、时长、比例、草稿与成片路径写入 Content OS 作品记录。
本机 `publish` 不等于发布到小红书；线上发布沿用单独的内容审核与发布任务。

## 与已有能力的分工

| 需求 | 入口 |
| --- | --- |
| 口播语义剪辑、可编辑多轨草稿、原生剪映导出 | 本 SOP + yichen-jianying-edit |
| 已有 Video Use 项目、FFmpeg 合成与它的动画流程 | video-use，按项目选择 |
| 动态字幕、片头或图解素材 | 已安装的 Remotion / spiral-text-intro 等，按需调用 |
| 纯文章、图文或播客音频 | 原 Content OS 对应工作流 |

上游为 source-available 的个人学习/非商业许可；商业内容生产需先取得作者书面授权。
skill 已安装、doctor 通过、真实作品验收是不同状态，交付时分别说明。
