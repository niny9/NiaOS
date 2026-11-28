# Weekly Report 输出合同

在既有 `reports/weekly/` 中使用当前周期的单一主报告；已经有 `career-review` 或 `career-control-loop` 文件时继续更新其既有名称，不再生成竞争版本。JSON 与 Markdown 是同一报告的两种表示。

## 报告头

包含 review_id、profile_id、周期起止、执行时间/Asia/Shanghai、market_as_of、Skill/评分版本、上周引用、数据根绑定状态、来源覆盖、`complete / partial` 与缺失原因。

开头用两三句写本周判断：职业目标是否改变、证据真正增加在哪里、最优先的动作。没有足够信息则写“暂无法判断”，不得复制上周分数当本周评估。

## 1. 市场/岗位变化

公司池覆盖表：公司/层级、查询时间、岗位簇、已核验变化、source link/type、发布时间、抓取日、地点/主体状态、对能力及行动的影响、反证/不可访问项。

单列长期能力标杆、技术观察，避免与当前可投岗位混算。保留 new/materially_changed/unchanged/closed/unavailable 数量与口径。

## 2. 项目逐项审计

表格：project_id/项目、阶段、本人 ownership、12 问证据与分数/unknown、五项横向检查、Gate、最大缺口、最小取证动作。主表逐项覆盖活跃项目，重点项目可另加详述。

如有四条 Eval 生长线、权益/任务经济性或一次性营销，按 project-audit 的专项规则补充，不假定本周全部完成。

## 3. 能力缺口变化

12 行：能力 ID、目标岗位标准/source、上周等级、本周等级、目标、gap、证据、delta/不可比原因、下一产物。保留旧矩阵中的全球化、落户、MBA 等约束状态。

“无新证据、不升级”“不可访问、暂无法评”“新证据纠错下调”分别说明。

## 4. 新增可证明资产

按主业结果、中英文简历候选、作品集、面试/英文讲解记录 artifact/project/claim ID、证据、本人贡献、Gate、可用范围、相对上周的变化。

列出新合格结果、新设计证据、待补/blocked，若没有新增验证成果明确写“0”；不可把新增文件数当能力提升。附 Offer 约束状态：上海主体/落户、AI core、全球化/美国长期路径、MBA/EMBA、组织质量；每项为证据支持的状态或 unknown。

## 5. 最危险偏航点

按严重性列出 1–3 项：证据/触发迹象、对主线的影响、owner、缓解动作、下周如何判断改善。真实性污染、只有方案没有归因结果、只有概念没有技术运行证据是检查项，不是每周预设结论。

## 6. 下周 Top3

恰好三行：rank、目标公司/岗位簇、能力/项目 ID、选择原因及各因子得分、动作、产物、量化验收、owner、due_at、时间预算/未知、依赖、停止条件。指定具体日期，不能写“尽快”。

## 7. 停止 / 降投入

事项、stop/reduce/continue、依据、时间/范围上限、释放资源（估计需标注）、接收的 Top3、owner、恢复条件、复查日；不擅自取消主业承诺。

## 8. 待补证据项目

project/claim ID、缺字段/冲突、原因、影响到的能力/简历、最小取证动作、owner、deadline、私有证据引用。包括不可访问台账、过期 JD、未核验数值、未来日期和归因缺失，避免遗漏坏消息。

## 回写与执行附录

每个目标记录 `resolved_location / record_id / operation / before→after摘要 / evidence_refs / written|unchanged|pending|failed / error`。

- Career Learning Log：E/J/Capability/Evidence 的新增或更新 ID。
- Career Market Registry：来源与岗位变动 ID。
- Career Insight Registry：事实、推断、反证及适用范围。
- Career Decision Registry：决策、依据、Top3、Stop-Doing、owner、复查日、推翻条件。
- Project Cards / claim Gate / Gap Matrix：关联 ID 与 schema_version。

若目标不存在或无权限，将 pending mutation 留在此附录，标明目标逻辑名称、拟更新字段与所需绑定；它是本次运行的待写清单，不能当第二套事实总账。报告保存不等于 Registry 全部写入成功。

## 阶段、行业视图与闭环补充（并入上述八段）

报告头附 strategy_decision_id、confirmed_at、effective_from、执行日期对应stage_gate、建议预算与实际可用时间。第1段区分主攻内容/营销/增长、Shopping过渡、技术标杆；不把新主线描述为市场已验证。

第2段附三项职业资产状态和一个真实任务的原判断/AI步骤/人工修正/采用者/变化/完整工时及模型成本；第3段附映射12维的content_growth_specialty；第4段分别评价作品复用、业务效果、自主选择/时间/决策权/职业机会。没有同质量基线则净节时待验证。

第6段先写上周Closure状态与Coach判断记录，再给阶段Gate过滤后的恰好Top3。第7段明确年底不新增研发/客户拓展、2027不全面重构或另建Marketing OS；第8段记录Content ID关联技术Trace与业务数据的缺项。年度建议值、实际值和差距分列；未测实际为unknown，Q1校准记录引用同一Decision ID。原八段、Resume Gate及回写状态不变。

跳槽窗口附加字段：`preparation_ready_at / interview_window / offer_decision_at / notice_at / handover_end / housing_bridge_status / onboard_window / performance_lock_status / benefit_conditions / timeline_confidence`。详细租期、评级和权益仅私有。第6段Top3兼顾在职准备与真实机会，不把求职全压到Q3；候选窗口及未确定条件引用 `transition_window_review_20261127`，不把建议改写成已确认辞职安排。

岗位—项目—训练进度并入第2/3/4/6段，使用[一体准备计划](role-project-interview-plan.md)：`plan_id / target_job_id / eligibility_status / project_id / evidence_refs / training_session_id / original_answer_ref / rubric_version / assessor_type / actual_outcome / next_retest_at / readiness_gate / weekly_hours_actual`。建议累计目标、实际值、差距与原因分列；unknown不是0。覆盖本地工作台、个人内容、主业与NEXIS的独立证据归属；训练分不抄进能力分，AI模拟不算招聘方认可。6月底准备Gate与离职/入职窗口分开；未达时给最小修复和重评日期，不机械延期全部计划。

长期路径补充并入原八段：报告头写`long_path_plan_id / active_transition_scenario / next_decision_at`；第1段核准确岗位和市场反证；第2–4段说明业务专长、经营现金/个人分配、职业决策权证据；第5段列竞业/资金/落户最大未知；第6段Top3对应下一进入Gate，个人工资/资金等仅私有；第8段列协议、补偿口径、资金压力测试和单位落户通道待核项。规划、用户陈述、推断和已验证结果分开。
