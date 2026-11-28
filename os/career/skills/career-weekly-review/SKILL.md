---
name: career-weekly-review
description: 执行统一版 Career OS 职业周检：复用岗位雷达、Career Learning Log 和现有 Registry，审计真实项目、12 维 AI PM 能力及简历证据，输出每周 Top3、停止投入项并回写既有系统。用于职业周检、能力缺口与求职准备度复盘。
---

# Career OS 统一职业周检

## Trigger

- “执行统一版 Career OS 周检”“Career OS 周检”“本周职业复盘”“检查能力缺口/职业偏航”。
- 每周自动运行：沿用现有 `career-os` 自动任务，每周一 09:00，`Asia/Shanghai`；不另建 scheduler。
- `career-os-weekly-review` 是口头别名，唯一 Skill ID 为 `career-weekly-review`。
- 用户提交项目周报、PRD、截图、口述进展或事实更正时，即时执行 [项目进展归档](../../workflows/project-progress-to-capability.md)，同批更新事实、工作流与原子能力；无需等待周检或再次提醒。单次项目更新只走该增量流程，不触发整套岗位扫描。
- 单次找岗位交给 job radar；单个工作 case 交给 career-reflection；月度趋势交给 monthly review。

核心链路：真实项目证据 → 项目审计 → 能力缺口 → Resume Asset Gate → Top3 / Stop-Doing → 原有 Log / Registry。岗位需求改变优先级，只有个人证据能够改变已证明能力。

## Strategy & Stage Gate（2026-11-27确认）

先读取[既有战略与年度计划](../../project-evidence/strategy-directions.md)，再读取私有 career_strategy / timeline 的 `strategy_revision` 与 `annual_plan_2027`。决策 `ai_content_growth_strategy_20261127`：年底保护期即刻生效，2027-01-01启动 AI Content & Growth / Content OS / 个人IP执行。公开文档是脱敏视图，不替代私有事实台账。

- 2026-12-31前：转正、既有主业交付、必要证据整理；不选新增研发、客户拓展、付费试点；旧Top3或旧timeline要求新原型/新Eval时，按新Gate延期并记录原因，不补做凑数。
- 2027-01起：以Content OS完整链路为核心，Claude生产基线→AS-IS审计→真实Trace/Eval/Context/State/Recovery→任务与渠道模型对照；不全面重构NIA OS、不另建Marketing OS。
- 每周先按执行日期解析阶段，再过滤候选，最后评分选Top3；历史补录按事件周期审计，下一步行动按实际执行日期Gate。全年数字为 `proposed_target`，Q1校准，未知实际值不能记0或完成。
- 三项职业资产：主业Consumer Growth、Content OS端到端技术与增长、NEXIS付费及复用。保留独立项目ID与归因，职业价值另验自主选择、时间、决策权与机会。

## Inputs

先按 [integration.md](references/integration.md) 解析唯一运行数据根目录及既有台账位置，再读取：

1. 已确认的 career_strategy、timeline、capability_map、resume_asset_pipeline、resume_fact_union（存在时）；用户最新明确更正优先，历史简历仅是待核验线索。
2. 上周报告、Capability Gap Matrix、Top3 执行结果、Stop-Doing、待补证据队列。
3. Career Learning Log；Career Market / Career Insight / Career Decision Registry 的既有记录。
4. 当前 Project Cards、项目事实底稿、变更记录、脱敏指标、Eval/实验/Trace、个人职责及第三方反馈。
5. 岗位雷达输出及本周可重新访问的官方 JD；四类资产：主业业务结果、中英文简历、AI 作品集、面试与英文讲解。

记录 `review_id = profile_id + period_start + period_end`、执行日期、市场信息截止日、时区、数据来源与缺项。默认复盘上一个完整周一至周日；用户指定区间优先，历史补录保持原区间，不能用文件修改时间代替事件日期。缺输入仍完成可做部分，未知项明确标记，不能填造数值。

## Market Intelligence

调用或读取已有 [career-job-radar](../career-job-radar/SKILL.md)，每周覆盖完整公司池；角色、优先级及桥接证据见 [targets-and-scoring.md](references/targets-and-scoring.md)。不得因为搜索失败缩小公司池。

- 每个岗位记录 company/job ID、title、岗位簇、地点/签约主体、职责、经验要求、原文链接、source type、发布/更新/抓取日期、核验状态。
- 与上周按 job ID 或规范化 URL 比较 `new / materially_changed / unchanged / closed / unavailable`。只有官方关闭证据才记 closed；页面失联不等于关闭。首次扫描是 baseline，不声称需求环比上涨。
- 技术信号只提取对岗位与实际项目有影响的官方产品文档、论文、发布说明；模型发布不等于 PM 岗位新增。
- 输出“变化 → 对哪个岗位簇/能力维度有影响 → 应保留/调整的动作”，保留反证、覆盖率、陈旧/不可访问来源。
- 上海实际办公地、主体与落户可行性、AI 核心决策权、国际用户/英文协作、美国长期路径、MBA/EMBA 的 leadership/impact/recommender 价值分别核验。未知不能当通过，不因公司名气推断签证、落户或调动资格。

## Project Interrogation

逐项覆盖当前项目底稿中的全部活跃项目，暂停/终止项目也要交代本周状态，不只挑漂亮案例。对每项按同一组问题取证：

1. 真实用户/业务问题是什么？规模、基线、失败代价是什么？
2. 为什么需要 AI？与规则、搜索、人工、无改动相比是否更好？
3. 实际 AI 能力在哪一层：规则、检索、生成、模型策略、工具调用还是 Agent？
4. 输入/输出、数据来源、系统边界与本人 ownership 是什么？
5. 模型、策略、质量和资源的取舍是什么？什么反证会改变决定？
6. Eval 的数据集、rubric、grader、基线、校准、版本、回归和上线门槛是什么？
7. 离线质量如何对应线上任务成功和业务指标？有无对照、观测窗与混杂因素？
8. 失败如何定位、回流数据、修复并回归？
9. 本人实际跑过什么查询、API、prototype、实验或调试？
10. MVP、资源和 scope 如何收敛，哪些内容被主动放弃？
11. 关键 owner、组织阻力、决策记录与本人推动是什么？
12. 增量价值、归因、净 ROI 与代价是什么？相对“不做”有何差异？

逐项保存答案、证据链接、阶段、缺项和下一步最小取证动作。采用 [评分锚点](references/targets-and-scoring.md) 评估 **项目证据成熟度**（12 项，各 0–4，满分 48），不是个人最终能力或招聘概率。分数不能替代 Gate。适用于主业具体场景的核对规则见 [project-audit.md](references/project-audit.md)。

## 12 维 AI PM Capability Matrix

统一使用下列 12 维，不能把上面的 12 个项目问题直接当能力表：

| ID | 能力维度 | 最小证据方向 |
|---|---|---|
| C01 | Product Judgment / Taste | 用户问题、取舍理由、反证及验证 |
| C02 | AI/LLM/Agent 技术理解 | 模型/检索/上下文/工具的边界与架构决策 |
| C03 | Eval 与实验 | 数据集、校准 rubric、运行结果与发布门槛 |
| C04 | Data Flywheel | 线上失败 → 标签/数据 → 迭代 → 回归结果 |
| C05 | SQL/数据/指标 | 可复核查询、漏斗、实验与归因 |
| C06 | Engineering Hands-on | 实际可运行的 API/SDK/prototype/调试记录 |
| C07 | Research→Product | 研究证据如何改变 MVP、需求和验证 |
| C08 | Agent/Harness | Tool、Memory、Context、Trace、权限与失败回放 |
| C09 | Scope/复杂执行 | 范围取舍、依赖、里程碑与实际交付 |
| C10 | Stakeholder Judgment | 权责判断、资源协调与决策记录 |
| C11 | Business/ROI | 增量、反事实、成本与可归因业务结果 |
| C12 | Ambiguity & Learning Velocity | 假设 → 实验 → 改变判断 → 下一轮证据 |

每行包含目标岗位标准及来源、上周/本周证据、当前等级、目标等级、gap、变化原因、最大缺口、下一产物、deadline、confidence。无新证据不升级；新证据推翻旧判断可以降级并保留更正依据。

采用 `ai_pm_12d_v1` 的 0–4 锚点。无法访问证据为 `unknown`；已检查材料但没有证明为 0（证据不足，不代表不会）。目标等级未核验为 unknown，不默认全是 4。旧 11 维 1–5、Learning Log L1–L7 不直接换算；用 [映射规则](references/targets-and-scoring.md) 在原有 Gap Matrix 中增加带版本的 12 维视图，保留旧历史及全球化/MBA/落户等约束。

## 横向要求：安全 / 隐私 / 可靠性 / 成本 / 延迟

每个项目、能力证据、资产 Gate、上线验收均检查五项；每项填 `pass / fail / unknown / not_applicable + 理由 + 证据 + owner`：

- 安全：高风险错误、权限/越权、滥用与人工兜底；健康场景的不确定性与专家复核。
- 隐私：数据用途/访问权限、最小化、脱敏、保存边界与对外可用范围。
- 可靠性：任务成功率、异常/失败类型、重试/回滚、回归与可回放性。
- 成本：每任务/每成功任务成本、人工复核和补贴成本；注明口径、币种及测量窗。
- 延迟：端到端分位数或受样本限制的实际观测值、超时/降级；无实测不能编 p95。

阈值按真实场景约定，不制造万能标准。安全/隐私 fail 阻止发布；其余关键项 fail/unknown 不得写“生产就绪”或“稳定提升”。不能用高总分抵消这些门槛。

## Resume Asset Gate

在既有 Project Card 与 claim 级账本上判定，沿用原验证字段并附 Gate 结论：

| Gate | 允许用途 | 通过条件 |
|---|---|---|
| Design evidence passed | 设计/研究/原型经历，准确使用“设计/研究/验证方案” | 实际产物、日期、本人职责及脱敏检查通过 |
| Result verified | 对应已证明结果的简历/STAR候选表述 | 项目背景/本人行动/结果完整；每项 claim 有原始证据、口径、观测窗、归因；横向门槛满足相应表述 |
| Candidate / evidence needed | 待补证据队列与内部草稿 | 已有线索，但项目完整性或某项 claim 未通过 |
| Blocked / disputed | 不进入投递稿、匹配的已证明能力或 MBA 成果 | 数值冲突、未来成果、拼接项目、保密问题、无法归因或夸大技术深度 |

先更新事实底稿和 Project Card，再把通过的 claims 交给既有 resume studio/precision applier 生成中英文候选表述。没有新合格证据时保持简历正文不变；不得为“本周有进展”制造完整 STAR。设计证据通过不等于业务结果通过。投递/发信不是周检动作。

## Evidence Policy 与 Truthfulness Guardrails

- 区分 `fact / user_report / inference / plan / unknown / disputed`；验证状态、保密级别与项目阶段分别记录。先前 AI 总结和旧简历不是独立证据。
- 最小证据字段：evidence ID、来源/可访问引用、事件日期、采集日期、对应 claim/project、本人职责、核验方式、适用范围、confidentiality、限制/反证。
- 官方 JD/招聘系统优先；第三方快照仅为线索，不能称“当前可投”。每周重查活跃岗位；超过 7 天未核验标 stale。技术文档记录版本；政策在 shortlist、终面、签约前重查当期官方来源。
- 计划、实现、已验证改善严格分开；不把 PRD 当上线，不把 Eval 设计当评测系统，不把工具使用当模型训练/Agent ownership。
- 业绩数字必须有基线、分子/分母、绝对/相对值、观测窗、对照/归因及来源。缺哪项就限制表述或留空；团队/主站数据不能算独立 App 或本人贡献。
- 进行中项目截至 review cutoff 只写已发生部分；未来结束日期只作计划。履历时长由已核实起止日期计算，实习/全职分开且不重复加总。
- 重叠调研样本不可相加；拆开的项目不能拼成一条大成果。用户自述可保留并明确标签，不自动升 verified。
- 现有材料冲突时保留原记录并标 disputed，隔离出正式输出；不为了好看挑最大数字。获新证据后记录 supersedes、更正理由与受影响资产。
- GitHub 只写可公开/已脱敏内容；公司原始指标、订单、个人信息、凭据及未脱敏截图留在已有私有证据库。使用不泄露内容的 evidence ID，不上传私有材料副本。

## Scoring Rubric、Top3 Priority Engine 与 Stop-Doing Gate

评分公式、证据锚点、缺数处理及同分规则见 [targets-and-scoring.md](references/targets-and-scoring.md)。三种分数分别记录：项目 0–48、能力各 0–4、行动优先级 0–100；都不是 offer 匹配概率。

先应用 Strategy & Stage Gate；真实性、安全/隐私和主业真实截止依赖继续优先，但不能借此启动保护期内新研发/客户拓展。再按需求、缺口、证据价值、紧迫性、可执行性、后续依赖选 **恰好 Top3**。每项写岗位/公司关联、能力 ID、行动、可交付产物、量化验收、owner、到期日、预计投入、依赖和停止条件。没有可靠候选时选择最小取证/修复动作，不能编工作或硬凑新产品。

每周做 Stop-Doing Gate：对重复 UI 重绘、泛资讯消费、无验证的学习、大而全无资源方案、平行 OS 框架、无增量的一次性活动逐项检查本周实际情况。输出 `stop / reduce / continue`、依据、释放时间、接收该时间的 Top3、恢复条件与复查日。建议停止的业务承诺仍需由实际 owner 决定，不能自动取消。

## Weekly Report

按 [weekly-report.md](references/weekly-report.md) 写一份主报告，固定包括：市场/岗位变化、项目逐项审计、能力缺口变化、新增可证明资产、最危险偏航点、Top3、停止/降投入、待补证据项目。既有中英文简历/作品集/面试/主业结果与 Offer 约束是资产审计的视图，不另起系统。

## Write-back / Registry Update

依 [integration.md](references/integration.md) 回写原有 Career Learning Log、Market / Insight / Decision Registry、Project Cards、Gap Matrix 与周报。按稳定 ID 去重，同一周期重跑只补差异；洞察与决策引用证据，决策保留可推翻条件。不得另建同名数据库、总账或评分系统。

路径找不到或写权限不足时：完成报告，将按目标台账分类的 pending mutations 放在本周报告内，说明实际成功/待写/失败；不新建替代 Registry，不声称同步成功。保留最小缺失位置问题供用户补充，不阻塞其他审计。

完成条件：八项周输出齐全；12 维与活跃项目均有证据/缺项；Top3 可验收；Stop-Doing 指向资源取舍；原台账写入结果可追踪；市场或证据失败已如实披露。自动执行不能隐含投递、联系他人、辞职、签 Offer 或提交申请的授权。

## 行业专项视图、Coach / Closure

保留 `ai_pm_12d_v1` 及旧矩阵历史；在同一 Gap Matrix 增加 `content_growth_specialty`，映射见[评分引用](references/targets-and-scoring.md)，不创建第13维或另一总分。战略改变本身不升能力分，岗位优先不等于当前岗位已核验。

Coach：先记录用户原判断、取舍、反证，再记录AI帮助、人工采纳/修正；输出可供用户判断的问题与证据，不替用户决定。Closure：上周每项Top3记录 `done / partial / blocked / deferred / stopped + 产物/验收/原因/下一步/owner/日期`；未闭环项先复核阶段、依赖与时间，不能原样滚动催做。

每周用一个真实任务追踪谁用了结果、发生什么变化；同质量人工净耗时含准备、核验、返工、维护，模型成本单列；作品与复用、业务效果、职业收益分开判定。Content ID关联业务数据与trace_id；因果、相关与未知分别表述。完整字段见[项目审计](references/project-audit.md)。保留Resume Gate，计划、目标和代码/文档数量不能当已证明收益。

## 跳槽时间窗复核

沿用[战略中的跳槽窗口补充](../../project-evidence/strategy-directions.md)，分开准备、面试、Offer、提离职、交接搬家和入职。原2027-08-15/09-05目标进入窗口复核，不作为唯一推荐日期；8–9月主窗口和10月备选均是待绩效、住房与岗位验证的建议。私有 `transition_window_review` 记录用户事实和未知项，不能从“绩效在6月”推定评级、奖金或离职影响已核实。

2月底前形成可投简历，3–4月小范围真实市场验证；不等全年Content OS/IP目标完成再投递。年中节点后按实际Offer、通知/交接时间和租房缓冲倒排。周检记录机会质量、反馈与约束变化；只有用户确认才能锁定或修订离职/入职日。住房截止不触发自动辞职，绩效未知不触发无限延期；上海/国际化/Offer DD/Resume Gate继续生效。

## 岗位—项目—面试一体准备（2026-11-28补充）

读取[执行参考](references/role-project-interview-plan.md)与私有`project_interview_readiness_plan`。本地工作台为个人NIA OS，主业工作台另归主业事实。以三项职业资产连接准确JD、真实任务、12维缺口与面试训练；不新增并行产品或评分总账。

先检查月度准备Gate及真实预算，再选Top3：2月底可投、3–4月校准、5月底作品集、6月底主投能力是建议；7–8月集中面试，具体入职仍按条件决定。Q1/全年原建议保留；记录内容旧频次规则与新目标的冲突，先测容量再调整，不能为了达数重复计内容。

复用`career-interview-lab`做原回答、追问、证据核查及48–72小时/7天变式复测。模拟评分、招聘方结果与能力证据分离；未作答为unknown，AI示例不是本人能力。原12维、Coach/Closure、Resume Gate和八段报告保持。当前官方索引样本不视作live_verified；投递前核硬条件与HC，不以负责人/资深岗位替代适配年限的候选。

## 长期业务与转换情景优先规则

新增[长期路径与竞业双方案](references/career-path-and-transition.md)，计划ID `career_path_transition_scenarios_20261128`。与旧单日必达、广泛P0列表冲突时，按用户最新上海大厂及长期业务专长约束、实际竞业/现金/住房/Offer证据处理，保留旧记录。读取私有strategy/timeline/career_capital的同版计划，不能只读半年准备表。

每月在原报告复核：当前业务锚点与准确JD、下一阶段进入/退出Gate、面试/Offer/通知/离职/入职各状态、竞业范围/期限/补偿、个人现金及NEXIS独立现金、落户通道与单位办理差距；季度复核市场与业务机制，年度复核2028–2036选择权与收入来源。未知费用/现金/期限不能当资金通过，不以待到账奖金或意向单支撑裸辞。

不开竞业按新岗前90天和低负荷维护安排；开竞业仅在真实允许范围经营，范围未明暂停争议业务并求文本核验；不自动使用旧Top3开展获客。补偿率和薪酬仅私有，用户预期晋升不记已涨薪。落户资格/年限按现行通道核验，不承诺大厂两年必落户。实际岗位须匹配真实全职年限，旧公司池继续扫描但观察标杆不算可投大厂。
