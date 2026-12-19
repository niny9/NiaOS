---
name: nia-content-production
description: 接续 NIA Content OS 的内容生产，包括选题、研究、写作、小红书图文和视频、商单、播客与公众号。根据账号、交付物和当前材料自动调用对应 Skill，也用于维护生产系统。
metadata:
  status: migration-work-in-progress
---

# NIA Content Production

唯一主入口；工程迁移中，不是正式发布版本。用户当前要求 → 真实性与素材许可 → 内容主线 → DESIGN.md / VOICE.md → 主设计引擎 → 辅助 Skill。

## 统一调用入口

先从上下文取账号、媒介、已完成阶段和用户要的交付物。能力清单见 [Skill 目录](../../catalog.json)，各渠道交接见 [统一工作流](../../../workflows/production.md)。在检出内优先读取目录所列的自有 Skill；外部工具按实际安装或已连接插件读取相应入口。确认已有选题、文案和证据后直接接续制作。

小红书栏目走下文分流。商单进 `nia-xhs-brand-collab`，承接已确认 Brief 和审批稿。技术播客进 `the-z-prompt-solo-workflow`，研究口播进 `research-podcast-tts`；已有语音或拍摄素材交视频 Skill。公众号进 [文章与草稿](../../wechat/wechat-draft/SKILL.md)。独立视频按素材和交付类型选用 `nia-video-editing-os` 或 `content-os-video-edit`。发布和数据回收按相应平台的真实回执与内容授权执行。

## AI 冲浪速报单题稿

只处理已选定的小红书 AI 账号速报。按刊物流程的读者测试记录独有证据、开场冲突、读者动作与逐页增量。用失败样本和同窗反馈复盘。用外部信源核对读者当下要做的决定，找一个改变答案的反例。先按“说人话”和 Humanizer-zh 校正文稿，再按[刊物流程](references/surf-digest.md)跑本地复核。审核前不出图，改稿后重验。人工确认前不得启用自动生成或扩展栏目。

## 账号与渠道范围

这里的三栏目、封面、发布画幅、标题正文、频率和指标属于 **Content OS → AI 小红书账号（Nia | AI Product Builder）→ 小红书渠道**，不是 Content OS 的所有账号与渠道规则。栏目仍为 AI 冲浪速报、文科生拆 AI、Build in Public。当前 research-upgrade 三张样页是简洁结构验版，用户已指出逻辑浅，内容深度未通过；不得将技术验收或允许归档解释为发布与深度验收通过。后续制作须补主题事实、机制、竞争解释、反证和条件影响，不能仅扩充节点或加装饰。

小红书自动生成暂停期间，只处理用户指定的稿件和阶段。排版验收、保存或单稿通过均不恢复其他栏目的自动生成，恢复须由用户明确发起。

AI 账号自动选题走 `scripts/external_topics.py`。只从近七天可追溯的外部来源起题，账号历史仅用于排重与复盘。跨栏目合并同一事件。候选问题和待审稿分开，进入制作前仍需核对来源、反证与实操边界。

## 接续当前任务

已有选题、讲稿或工程就接着做，不重新造题或强制完整生产。维护系统不创建虚构内容记录。输入分流可运行 `python3 <本目录>/scripts/control.py route --input-kind topic --series explain`；输入类型还包括 script/html/raw_video/mixed/reference_video/final_video/cover，系列为 surf/explain/build。该命令只定位阶段和真实 Skill 路径，不代表已经制作产物。

现有选题记录仍走 `python3 ~/NiaOS/os/content/content-inbox.py`；开发环境 `python3 scripts/content/inbox.py --terminal-env`。先 list/show 找到已有记录，未存在才 capture。production 返回本版本目录，从第一个 ready 阶段读取 TASK.md 和原版 Skill；真实产物验收后才 verify-production。已有文字不重复 run。内容生产时显式传 `--model claude-fable-5-2`，不改变用户全局或历史阶段默认配置。

工程维护的本地文件与验证报告可直接保存在本目录，无需先通过内容收件箱。

## 制作前先确定小红书发布物

新 Idea 先读取 [编辑决策规则](references/editorial-policy.md)，交付栏目与媒介选择理由、读者承诺、证据状态、页数/时长、逐页/逐秒职责、标题正文、封面承诺、主指标公式与基线，再制作 HTML。`route` 返回 `publication_plan` 和 `editorial_preflight` 供编辑执行；路由器不自动证明这些条件通过。图文、真人讲解视频、过程记录各有内容结构；不默认同题三发。历史 Personal Agent 案例见 [内容制作规格](examples/personal-agent/personal-agent-case.md)。

已有 HTML 或成片继续现有阶段，发现缺少契约时标记待核实，不无条件重新开题。张数和时长是起始规格；以承诺与真实材料调整。速报不要求露脸。

## 页面逻辑先于模板

新的图文或拆页返修先读 [页面逻辑](references/page-logic.md)。用既有材料固定受众、主判断和承诺，每页明确回答什么、提供什么新信息，再选择证据地图/任务流程/条件建议/交付对照等结构。通用注意事项不得挤掉主题事实和同一任务的具体例子。选题不适合某栏时不硬凑对应页数。历史 Personal Agent 输入见 [story-spec.json](examples/personal-agent/story-spec.json)。

## 研究交接、分析图与 IP

新的快报与拆 AI 研究调用 `market-os-decision-research`，先读 [Market 研究交接](references/market-research-handoff.md)，以同一份 research-bundle.json 把来源、论点、数值口径、反证和关系交给编辑；`research-check --input 文件` 调用 Market 的共享检查器。Build 优先本人过程证据，涉及外部能力判断时使用同一交接。检查器 PASS 只说明结构可读，不表示论点属实或内容可发布。

返修信息密度与整体表述时读 [分析与编辑](references/analysis-editorial.md)，再选 `evidence-graph` / `comparison-matrix` / `research-swimlane`。单题快报按证据决定篇幅。研究交接按 [阅读任务](references/page-logic.md) 核对事实、推论和读者决策。多条独立新闻汇编时走 [速报刊物流程](references/surf-digest.md)，用封面、目录和逐条新闻页单独验收；其他栏目按承诺。新闻时效按事件及原文核对。速报使用 NeoOS 2.0，旧 A/B 只作历史参考，按 [IP 使用](references/ip-usage.md) 指向实际节点、矩阵行或泳道；HTML 承载可编辑的论点、关系、来源和注释，生成猫图不作为实验证据。

## 模块选择与先后

2026-11-30 品牌修订：以用户《Nia 审美》为依据，冷白灰黑主色、中性无衬线、局部灰冷粉，读取 DESIGN.md 和 references/series-workflow.md。三栏共用品牌与真实性流程，按 references/series-profiles.json 分别制作；不用三套互不相关的主题，也不把所有栏目制成讲解 HTML。最新用户要求覆盖历史默认色。

- 选题继承已安装 `nia-xhs-topic-gate` 的六层 Gate、原 100 分体系、四支柱和每周最多一篇／每月一个主 Case。账号定位不变，不擅自增加配额。
- 研究读 [modules/research.md](modules/research.md)，保存原始证据及反例；不得把官方报告、程序构造样例或假设写成本人模型实测。
- 写作读 [VOICE.md](VOICE.md)、[modules/editorial.md](modules/editorial.md)、[adapters/writing.md](adapters/writing.md)：研究 → 判断 → 完整口播 → 叙事审查 → 拆页。事实先锁定，写作引擎一次选一个，不让四家机械串行改写。
- 视觉读 [DESIGN.md](DESIGN.md)、[adapters/design.md](adapters/design.md)。小红书图文按1080×1440制作，视频插片按1080×1920制作；仅显式档案/研究演示使用1440×900。三个系列不强制完整HTML。当前 HFE 同一两页真实候选在 benchmarks/hfe/designs，逐页截图在 renders；按实际看图反馈返修，选择主方向后再扩成正式作品。
- 封面自动接续 `nia-xhs-cover`：从已有内容契约继承栏目、标题、媒介和证据状态，生成可编辑HTML、1080×1440 PNG与270×360缩略图；不要让用户再记入口名。可运行 `route --input-kind cover --series explain`。真人素材保留本地。
- 图文正文可运行 `scripts/render_publication.py --input 内容JSON --output 输出目录`；格式见 [发布画面输入](references/publication-input.md)。封面算作总张数第1张，不另加一张。
- HTML 阶段保留 `nia-xhs-interactive-html`（`nia-xhs-html` 为兼容简称）的交互、证据与浏览器验收能力；先读取 `route.html_presentation`，再按栏目选择不同宏结构、画面比例和交互，不能把同一套页面换标题或配色后复用。显式多引擎 Benchmark 时以当前用户要求为准。外部默认配色、图片生成、网页尺寸不覆盖用户规则。
- 视频读 [modules/media.md](modules/media.md)、[adapters/editing.md](adapters/editing.md)，接续 `content-os-video-edit` / `nia-video-editing-os`。ChatCut 先读真实项目及素材；没有权限或真人素材只交真实可做的物料和拍摄 Brief，不能宣称有正式成片。
- 学习读 [modules/learning.md](modules/learning.md)。比较作品复用、业务变化、个人职业收益，人工净耗时计入核验返工维护，记录实际模型成本；没有基线标待验证。

## 真实验证

`python3 <本目录>/scripts/control.py dependency-inventory` 只报告本地可发现性；完整来源、Commit、许可证、调用及实际输出见 evals/dependency-registry.json。安装 ≠ 调用 ≠ 输出核验。

`evidence-check --manifest 文件` 验本地相对路径、SHA256、来源、许可和解码；`edit-plan-check --manifest 文件` 验实际素材范围与时间轴；`release-check --manifest 文件` 合并技术检查和外部研究／叙事／视觉／文字／真实性／许可审查，视频额外需剪辑与音画检查。必需项 FAIL、UNVERIFIED 或缺失都会阻断。CLI 不鉴定审核人身份、不证明审美、不代替真人试读，也不发布内容。

回归：`python3 -m unittest discover -s <本目录>/tests -v`。测试使用明确合成 fixture，不是模型实测。

对外作品不得出现 NiaOS、NIA Content OS、雇主内部资料或非公开项目。GitHub 是公开仓库；私有提示输入、原片、运行数据库与授权未核定的图片不提交。保留历史 Skill 原文件，兼容状态见 references/legacy-migration.md。使用与限制见 README.md，当前验收见 evals/acceptance.md。


## 深度返修的实际案例

用户指出内容浅时，可参考 [工具链内容返修](examples/toolchain-depth/depth-review.md) 与其 publication.json：先核对源项目已有的分析、自检和确认能力，再提出可检验的竞争解释；不能为了制造痛点而把项目概括成只抓取、只出提示词。给出同等质量、人工与等待时间、一次与持续成本、顺序学习影响的对照办法。该案例为资料拆解及待执行方案，内容深度仍待作者审阅，不作为已通过标准。


## 视觉偏硬时的接续

用户反馈粗黑标题、封闭表格或报告感太强时，按 [四页视觉返修](examples/toolchain-depth/visual-soft.md) 选择 soft-editorial。该 profile 用轻字重、开放对照、轻线关系图、柔和批注与分步短笺保留信息密度；当前正文默认采用编辑视觉，证据图、矩阵、泳道与行动页使用已确认的 soft-editorial 组件。复现旧版时才显式设 `visual_profile: legacy`。事实、来源、条件、计划状态必须保留，修改后看实际手机与原尺寸画面。已选猫型按节点参与解释，主题不适合时省略。


## 报道与解释深度（2026-12-12）

用户已认可柔和视觉，但要求内容深度对标 WSJ/BBC。先读 [研究与解释深度](references/editorial-depth-standard.md)，按原文证据完成研究备忘录与可独立阅读的解释稿，再拆页、压缩和渲染。三份产品说明不能作为同一效果主张的独立互证；多个待检验解释不是调查发现。每页关联具体论点、稿件段落和原文位置，检查删减是否扩大主张。核心材料不足时补研究或缩小承诺，不让复杂图替代报道。参考 [旧稿审计](examples/toolchain-depth/editorial-depth-audit.md) 与 [下一步报道计划](examples/toolchain-depth/reporting-brief.md)，后者未执行，不能当成果。媒体公开原则是参考，不代表已达到其报道能力或得到其认可。


## Content OS 调用与归属

内容判断、脚本、设计方案和返修显式调用 `claude-fable-5-2`。按当前任务选取获准的上下文，使用 `os/content/scripts/run_fable.py` 并保留回执。检索、截图、渲染、转写、格式检查与 Git 同步由对应工具执行。模型异常或回执型号不符时保留未完成状态。
跨账号任务从 [Content OS](../../content-os/SKILL.md) 进入。


## 从读者任务确定打法

小红书新选题及重写先读 [读者任务与内容打法](references/reader-task-strategy.md)。先说明谁此刻卡在哪里、读者能带走什么，再定栏目、主打法和首帧的可核对证据。HTML只承担有用的对照、步骤或可保存清单。[同稿改图卡案例](examples/reader-task-card/editorial.md)展示一次完整交接。

## 工作台接续

小红书按本地输入分流可用 `python3 skills/xiaohongshu/nia-content-production/scripts/control.py route --material "实操复盘.html"`，明确的栏目和阶段优先。此命令仅识别任务，不能证明已研究或已发布。NeoOS 2.0 使用 accounts/nia-ai/ip/README.md，neoos-draft.svg 与 neoos.css 只用于待核对的研究稿预览，历史样例保留原始形象。

自有 Skill 更新默认在 niny9/NiaOS 的 os/content 对应路径完成，按本目录树 AGENTS.md 测试并复核可公开内容，提交后用 scripts/sync_verified.py 核验远端 main。
跨渠道输入由 `python3 scripts/skill_registry.py --material "材料名称或简述"` 分流。命令在 os/content 下运行，仅输出已有入口和后续步骤。

### 公开来源与本机复核

从仓库根目录运行 `python3 os/content/scripts/skill_registry.py --provider-audit`。同名入口、替代工具、实际授权和结果验收分别核对。ChatCut 的子命令只从对应插件解析。工程版本或授权不满足时，原版视频 Skill 可先生成本机试剪，保留字幕、解码回执与待审状态。

以下命令从本 Skill 目录运行。每项只在本机处理，不传原材料。

- 研究补充包用 `scripts/research_desk.py` 的 `bind` 绑定原文位置，用 `validate` 核对 Market 交接、来源分组、反证和逐页判断。保持未批准状态，结构检查通过不代表事实已获审核。
- `python3 scripts/label_audit.py <公开数据压缩包>` 复算 UCI Bank Marketing 标签分布，仅返回聚合值。数据出处与授权见脚本。
- `python3 scripts/replay_evidence.py` 复跑同样本成本示例和 Git 补丁交接实验。模拟成本不能作为实际损失，补丁实验不评估模型能力。
- `scripts/copy_review.py` 的 `inspect_copy` 在原有语言和事实检查之外标记可疑措辞。参考 humanizer-zh 和 shuorenhua 保留原有事实与语气。不要据此推断作者、替换引文或自动放行。
