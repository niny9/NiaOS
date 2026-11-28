---
name: career-job-radar
description: 采集 Career OS 目标公司与岗位簇的有来源职位快照，为统一职业周检提供市场输入；不负责自动投递。
---

# Career Job Radar

复用既有本地 radar 与手工核验输入，不新建爬虫或职位数据库。先读取 active Career OS 的 career_strategy，再按 [公司池与岗位簇](../career-weekly-review/references/targets-and-scoring.md) 完整扫描。

每条职位记录公司、job ID/title、岗位簇、实际地点/主体、职责、经验要求、source URL/type、发布时间、采集/核验时间、状态。优先官方招聘页，第三方仅作待核验线索；搜索失败记录 empty/unavailable，禁止 mock 补齐。

输出沿用 `data/jobs/manual_jobs.json`、`outputs/career-job-radar/job_search_results.json` 和既有 Market Registry；schema 与数据根先按 [binding 规则](../career-weekly-review/references/integration.md) 核对。是否 new/changed/closed 必须有对比证据，失联不等于关闭。

采集结果交给 [career-weekly-review](../career-weekly-review/SKILL.md) 做个人能力与行动决策。每周运行由同一 orchestrator/自动任务复用，不额外创建一份周检或重复扫描。不得联系招聘方或自动投递。

## 2027主线筛选

按用户2026-11-27确认、2027-01-01生效的策略，优先AI内容/创作者产品、Creative Agent、内容理解与分发、内容增长和AI营销技术；AI Shopping为过渡，Core Models/Research/Eval/Harness/FDE为技术标杆。旧岗位ID与历史快照保留，新增岗位簇见评分引用。保护期只读扫描不得转成新增客户拓展/研发Top3；不更改现有自动任务。上海、国际化、落户、Offer DD、MBA约束逐岗位核验。

## 为项目与面试训练提供准确岗位

读取[岗位—项目—面试计划](../career-weekly-review/references/role-project-interview-plan.md)。对每个候选附`eligibility_status`及缺项，将匹配年限的主投候选、条件候选、资深/负责人能力标杆分开；不能混入校招/实习充当社招机会。职责相似不等于经验条件已通过。

官方搜索索引可作训练来源，但注明`official_search_snapshot`、抓取日、发布时间未知及动态详情核验限制；未确认实时HC不得标`live_verified`。本次定向样本不替代周检完整公司池扫描；把准确JD要求与现有project_id、C01–C12及训练题关联。投递前重新核实，不自动投递或联系他人。

下一份按[长期路径](../career-weekly-review/references/career-path-and-transition.md)优先上海大厂的AI创作者产品/Creative Agent适配年限岗位；内容互动/增长为有迁移证据的相邻入口。原模型公司/实验室池保留观察，不自动满足大厂约束。采集地点/主体/经验条件与国际化职责，落户资格另按官方与单位核验；不能用创业公司职位或过期JD补齐可投数量。
