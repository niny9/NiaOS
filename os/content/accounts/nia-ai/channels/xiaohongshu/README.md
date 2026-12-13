# 小红书渠道说明

## 层级定位

本渠道位于 Content OS → AI 小红书账号（Nia | AI Product Builder）→ 小红书渠道，承载三个栏目的内容生产：AI冲浪速报、文科生拆AI、Build in Public。这是同一账号同一渠道下的三个栏目；本次规则不自动扩展到其他账号、平台或生活 Vlog。

## 渠道规则

研究侧调用 Market OS 核验来源、口径与反证，Content OS 接收论点与证据并完成编辑转译，但版式配置、尺寸标准、页数限制等由本渠道独立定义：

- 版式：图文1080×1440；视频插片1080×1920；仅显式档案使用桌面画幅
- 页数：速报类最多5页含封面，拆解与实操按内容承诺控制
- 结构：封面+标题+正文+来源标注
- 视觉：已选 A/B 猫IP按具体节点参与讲解或追问，不设固定主副角色
- 技术：三种原生HTML图式，Chromium八档宽度响应式验证通过

## 当前状态

| 维度 | 状态 | 说明 |
|------|------|------|
| 技术验证 | ✓ 通过 | 既有36项回归、三张样页浏览器检查通过；模型回执可查 |
| 结构版本 | ✓ 完成 | 三张各1页的简洁结构验版，非完整待发布内容或深度标杆 |
| 内容深度 | ✗ 未通过 | 用户2026-12-03反馈逻辑太浅；研究与具体主题的论证仍需补齐 |
| 传播效果 | - 未验证 | 无真实发布记录和指标反馈 |

## 三栏目差异

**AI冲浪速报**：时效性优先，聚合多来源技术更新，需明确事实→机制→影响链条，5页内完成。

**文科生拆AI**：解释性优先，需竞争解释对比、条件边界、反证举例，页数弹性但避免堆砌节点。

**Build in Public**：记录真实原始判断、AI协助环节、采纳/修正决策、产物实际使用者和变化，需有对比参照而非单次流水账。

## 后续深度验收项

1. 主题事实来源：核心判断按问题交叉核验独立来源；同一报告的转载不算独立证据，只有官方声称时标清范围
2. 机制层解释：不止现象罗列，需给出why和条件边界
3. 反证或限制：承认适用范围，非全称判断
4. 实际案例：Build栏目需真实任务记录，涉及改善声明时需可比的时间/效果记录；缺少基线则标未知
5. 作者判断保留：模板执行不等于研究完成，保留人工定义问题和最终判断权

当前仅归档为结构原型。后续先补研究与真实案例，再进行内容深度审查；不以增加节点、IP或缩小字号代替分析。

## 工程入口与归档

- [Content OS 总览](../../../../README.md)
- [主生产 Skill](../../../../skills/xiaohongshu/nia-content-production/SKILL.md)与[栏目配置](../../../../skills/xiaohongshu/nia-content-production/references/series-profiles.json)
- [本轮结构与研究交接记录](../../../../workflows/research-upgrade-2026-12-03.md)
- [简洁结构样例](../../../../skills/xiaohongshu/nia-content-production/examples/research-upgrade/)，内容深度状态：NOT_ACCEPTED

本渠道继续使用每周最多1篇、每月1个主Case的容量约束，不因设三个栏目增加配额。工程归档获准、技术检查通过、内容深度通过和发布效果分别记录。


## Fable 深度返修草稿（2026-12-03）

新增 [工具链采用判断案例](../../../../skills/xiaohongshu/nia-content-production/examples/toolchain-depth/editorial.md)：四页拆解正文，分别核对项目职责、区分竞争解释、设计研究交接和同题对照。正文、来源交接、逐页审查与模型回执在同目录。归属仍为本账号小红书渠道的“文科生拆 AI”。源项目未做组合实测，效果未知；这次是研究与表达返修草稿，内容深度 AWAITING_REVIEW，不能覆盖前三张原型的 NOT_ACCEPTED 状态。


## 研究与解释深度

视觉方案获用户认可，现有工具链案例的内容深度仍需补证。新稿按报道问题、证据矩阵、研究备忘录、完整解释稿与逐页映射制作。深度验收及既有样例的后续任务已归档。[深度标准](../../../../skills/xiaohongshu/nia-content-production/references/editorial-depth-standard.md) · [现稿审查](../../../../skills/xiaohongshu/nia-content-production/examples/toolchain-depth/editorial-depth-audit.md)


## 当前 HTML 样板

新正文和封面使用轻量编辑视觉。各栏目分别保留事件证据、机制解释与真实过程的阅读重点。可先看 [当前样稿输入](../../../../skills/xiaohongshu/nia-content-production/examples/toolchain-depth/publication-soft.json)，早期 HFE 和三栏样稿留作制作记录。


## 读者任务与内容打法

从读者的具体任务出发，先选栏目与主打法，再定首帧承诺、证据和 HTML 的用途。60/20/10/10 作为试排建议，后续用账号数据修订。[做法与复盘](../../../../skills/xiaohongshu/nia-content-production/references/reader-task-strategy.md) · [同稿图卡完整案例](../../../../skills/xiaohongshu/nia-content-production/examples/reader-task-card/editorial.md)

## 三栏目端到端验收（2026-12-13）

分别从实际选题池走完速报、拆 AI、Build 的研究、成稿、封面、正文与导出。见[验收记录](acceptance/2026-12-13.md)。三条继续按账号容量选稿，发布决定与效果后续记账。

## AI 冲浪速报周末版

多条新闻围绕同一个工作问题时，走[速报刊物流程](../../../../skills/xiaohongshu/nia-content-production/references/surf-digest.md)。封面给一个承诺，目录标明图页，读者按自己的任务跳读。沿用已有猫 IP，在统一位置署名短评。2026-12-13 样稿采用 8 张暖白编辑图，核验点包括 API 长任务上限、两次外发确认和转写的两种时长条件。

[跨工作台可复跑归档](acceptance/2026-12-13-replay/README.md)收齐四组结构输入、发稿文案、研究记录与模型回执。
