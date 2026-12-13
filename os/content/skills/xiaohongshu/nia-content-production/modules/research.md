# 研究模块

Topic Gate 保留原六层 Gate 与100分体系。研究复杂度不改变账号定位、容量与作者判断。

新快报与拆 AI 研究由 `market-os-decision-research` 提供，先读取其 SKILL.md 和本技能 [研究交接规范](../references/market-research-handoff.md)。按该问题调用 Market 的来源核验、量化口径、独立性、反证与冲突分析能力；单条内容不机械扩展为全球市场研究。

输出 `research-bundle.json`：来源及原始出处、逐条论点、证据边界、数据分母、反证与关系；必要时另存可回溯的研究稿和CSV。Content 负责读者任务、作者判断、标题正文、逐页承诺和发布画面，不重新编造研究结论。

运行 `python3 scripts/control.py research-check --input research-bundle.json`。同一个 Market 检查器校验交接结构；通过不证明真实性、来源质量或分析深度，仍要逐条读源并审阅论证。没有足够证据时缩小承诺或保留未知。

Build in Public 的主要证据是本人判断、操作、产物与反馈；无原始记录不把计划写成完成。外部产品或市场判断仍接 Market。来源图片另走 evidence-check 的素材真实性与许可检查。


内容深度返修先读 [报道与解释深度](../references/editorial-depth-standard.md)。研究交接除结构化字段外，需有解释备忘录：哪些事实支持主判断，什么竞争解释尚不能排除，缺什么会改变结论；按问题选用背景、基线、机制、影响，不机械凑来源或框架。产品说明与实际效果分别研究。
