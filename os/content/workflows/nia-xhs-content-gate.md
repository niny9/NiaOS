# NIA 选题与内容制作接入

内容策略的唯一正文是 [nia-xhs-topic-gate](../skills/xiaohongshu/nia-xhs-topic-gate/SKILL.md)。触发语、输出模板与安装说明见 [Skill README](../skills/xiaohongshu/nia-xhs-topic-gate/README.md)。

## 工作流

```text
用户 Idea／现有材料
→ NIA Gate（已有结论时复用；局部任务简短校验）
→ 主支柱、用户题、内容契约
→ 真实 Build / Eval / Case 与证据
→ 文案与内容结构
→ 需要 HTML 时自动调用 nia-xhs-interactive-html 制作并验收
→ 按本次范围继续封面／标题／正文／逐页口播或视频素材
→ 五项内容校验
→ 可复用资产与周坑位建议
```

每周最多 1 篇，每月围绕 1 个主 Case；此文档不创建自动排期或平台发布任务。已知材料足够时直接推进，缺失实测或截图时先交付可完成部分，并准确标明待补项。

## HTML 是整体内容生产中的一个 Skill 环节

正式入口：[nia-xhs-interactive-html](../skills/xiaohongshu/nia-xhs-interactive-html/SKILL.md)，历史简称 `nia-xhs-html`。它负责产出 HTML，不是要求用户另行启动的设置工具。

- **自动进入**：用户在 NIA 内容任务中说“生成 HTML”“把这篇做成网页”“按这个出一版”，或整体任务已经进入 HTML 制作阶段，Codex 自动读取并执行此 Skill，无需用户点名、运行命令或确认调用。
- **输入**：复用当前已确定的选题、人群与问题、内容契约、文案／结构、真实图片及来源、实验状态和交付范围。已有结论不重跑选题，已有素材不要求重填。
- **制作**：先用适合内容的成熟设计基础，再适配 NIA 排版、内容配色与交互；完成实际文件与浏览器验收。
- **输出与后续**：交回可预览 HTML、素材、页面顺序／标识、来源、验收结果和待补证据。按原任务继续逐页口播、录屏、视频或发布素材；仅要 HTML 时交付到这里。
- **避免循环**：Gate 已交出的内容结论由 HTML 环节直接使用，不在两个 Skill 之间反复调用。缺少真实证据时保留准确状态，不编造结果。
- **设置请求**：仅在用户要求修改 Skill 或默认交互／视觉时进入维护模式；不因此制造新选题。

此处规定 Codex 的内容生产衔接。旧文本执行器可以发现 Skill 正文，但不具备生成文件、截图与浏览器验收能力，不能把一次文本调用记为 HTML 已完成。

## 使用状态

- 仓库文件：规则可版本化、可迁移。
- Content OS 的分类目录保存自有 Skill，兼容 .skill.md 使用相对链接。
- Codex：将 Skill 文件夹注册到本机可发现目录，相关新会话可按描述匹配。
- GitHub 上传、Codex 发现、内容生成、浏览器验收、社交平台发布分别核实；完成其中一步不能代替其他步骤。

旧文本执行器目前只把 Skill 正文与输入交给文本模型。它能做评估和文案建议；执行实验、读取另一个 Skill、采集真实截图、制作文件及浏览器检查，需要有对应工具的 Codex 会话继续完成。


## 2026-12-02 媒介与封面接入

总入口先定栏目和发布媒介。封面自动调用[nia-xhs-cover](../skills/xiaohongshu/nia-xhs-cover/SKILL.md)；正文按[媒介画面配置](../skills/xiaohongshu/nia-content-production/references/series-html-profiles.json)制作。图文1080×1440、视频插片1080×1920；1440×900仅显式档案/研究演示。封面PNG来自实际浏览器导出，原生HTML保留编辑能力；没有实测/新事件时标明样张或计划。
