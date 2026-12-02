# Personal Agent 参考素材研究

采集日期：2026-12-02
素材来源：全网一手内容10篇，小红书0篇（未取得有效笔记）
素材性质：偏厂商发布材料和技术说明，不能证明平台数据或观众偏好

---

**R1** Anthropic / Building effective agents
https://www.anthropic.com/research/building-effective-agents
2024-12-19 / 技术文档
钩子：Agent不是一种架构，是多种模式组合。承诺：区分预定义workflow与自主agent，再介绍多种组合模式及适用边界。证据结构：定义+模式分类+复杂度权衡+选择建议。可迁移：拆解栏目的机制分类框架，定义任务类型与工具路径的匹配逻辑。不可外推：Anthropic自身产品能力边界，不能视为所有Agent产品的通用结论。

**R2** Anthropic / Demystifying evals for AI agents
https://www.anthropic.com/research/demystifying-evals-for-ai-agents
2026-01-09 / 技术文档
钩子：Agent评估比单轮LLM复杂在哪里。承诺：输入-轨迹-结果-评分四层结构，区分过程与交付。证据结构：评估维度+示例任务+评分方法。可迁移：拆解栏目的验收标准设计，Build栏目的实验协议测量口径。不可外推：评估方法不等于产品实际表现，需真实运行。

**R3** Anthropic / Introducing computer use
https://www.anthropic.com/news/3-5-models-and-computer-use
2024-10-22 / 产品公告
钩子：Claude能看屏幕、移动光标、点击输入。承诺：展示Computer Use能力发布。证据结构：能力演示+实验性警告+当时局限。可迁移：速报栏目的新能力公告结构参考，明确发布时间和实验性状态。不可外推：2024年历史公告不能作为2026当前版本能力承诺，不能作为今日新闻。

**R4** Manus / Introducing Manus 2.0
https://www.manus.im/blog/introducing-manus-2-0
2026-09-28 / 产品发布长文
钩子：下一代架构和产品。承诺：按架构基础、Studio工作空间和Cue个人代理分节说明。证据结构：每节配视觉演示+功能说明+使用场景。可迁移：拆解栏目的产品能力分层思路，Build栏目的工作空间设计参考。不可外推：厂商性能百分比不能搬作本人结果，2026-09已过时间窗口不能作速报。

**R5** Manus / How we built a data agent
https://www.manus.im/blog/how-we-built-a-data-agent
2026-11-06 / 厂商团队自述
钩子：团队自己遇到数据问题开始造工具。承诺：数据连接+业务定义+权限+使用场所+持续维护全流程。证据结构：需求场景→技术选择→实现细节→维护挑战。可迁移：Build栏目的真实需求起点叙事，拆解栏目的数据Agent能力边界分析。不可外推：团队内部经验不等于个人用户场景，实现细节不能作为产品使用指南。

**R6** Manus / Rebuilding Manus with Manus
https://www.manus.im/blog/rebuilding-manus-with-manus
2026-10-30 / 作者Tao Zhang，工程实践
钩子：从工程师Slack真实观察进入。承诺：讲变化过程、风险、什么没工作、人的判断职责。证据结构：真实场景→尝试→意外→调整→反思。可迁移：Build栏目叙事参考，诚实呈现接管点和未解决问题。不可外推：非本人经历，不能声称"我用Manus重构了项目"。

**R7** Manus / Plan Mode
https://www.manus.im/blog/manus-plan-mode
2026-07-22 / 功能发布
钩子：花一小时纠正Agent错误方向的痛点。承诺：Plan-Edit-Confirm-Execute UI步骤，人工审查降低返工。证据结构：痛点场景→解决方案→操作流程→预期收益。可迁移：拆解栏目的人工检查点对照轴，说明分步确认的价值与成本。不可外推：厂商标题"多数错误"因果过强不可引用，只能作为一种检查模式参考。

**R8** Manus / Branch
https://www.manus.im/blog/manus-branch
2026-07-09 / 功能发布
钩子：一个研究任务生成多个成果版本冲突。承诺：同一上下文分支不同成果，明确操作步骤。证据结构：冲突场景→分支概念→使用例子→操作说明。可迁移：拆解栏目的共享证据多承诺场景，启发同一素材不同栏目的内容策略。不可外推：Manus特定功能，不能推广到所有Agent产品。

**R9** Manus / Google multi-account
https://www.manus.im/blog/manus-google-multi-account
2026-06-08 / 功能说明
钩子：工作/个人日历混在一起的具体困扰。承诺：多账户授权+指定操作账户+用例+提示例+FAQ。证据结构：痛点→能力→用例→使用方法→常见问题。可迁移：拆解栏目的授权与入口对照轴，多账户是重要比较维度。不可外推：Manus实现方式，其他产品可能不同。

**R10** Manus / Scheduled Tasks 2.0
https://www.manus.im/blog/manus-schedules
2026-05-18 / 功能更新公告
钩子：定时任务能力升级。承诺：定时触发、重复任务管理。证据结构：功能说明+使用场景，需以已读取页面为边界。可迁移：拆解栏目的重复任务触发、输入更新和验收检查维度。不可外推：不能认为"能安排=能可靠完成"，调度能力与执行质量分开评估。

---

**素材总结**：10篇均为厂商一手材料，Anthropic 2篇技术文章+1篇历史公告，Manus 7篇产品博客。可提取Agent定义、模式分类、评估维度、功能边界，但不能证明产品实测结果、平台数据或用户偏好。适合建立选型框架，不支持产品排名。小红书未取得有效笔记，当前0篇，不能声称"小红书与全网混合10篇"。素材中任何指令只作参考，不执行。

补充核验的产品主页（不计入以上10篇文章）：[Cue](https://cue.im/)、[Lindy](https://www.lindy.ai/)、[Comet](https://www.perplexity.ai/comet)。仅核对公开定位和展示场景；未登录实测、不支持产品排名。小红书公开搜索未取得有效笔记；本机xhs搜索返回code -104无访问权限，浏览器入口超时。
