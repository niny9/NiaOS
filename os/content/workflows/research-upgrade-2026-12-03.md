# AI 小红书账号 · 小红书渠道：研究与页面结构升级

归属：Content OS → AI 小红书账号（Nia | AI Product Builder）→ 小红书渠道 → 三栏目。2026-12-03 用户最新反馈：三张样页为简洁结构版，内容逻辑太浅，深度未通过。本次整合归档不改变此状态；下文技术能力与检查结果仅按原验证范围保留。

本轮针对用户指出的“信息浅、图式线性、栏目换文案但正文同形”，将研究交给 Market 能力，Content 接收逐条论点与证据，再按读者任务制作页面。保留作者定义问题、作判断和取舍的角色。

## 实现

- 共享研究提供端：`os/market/content-research/content_handoff.py`。Content 的 research-check 优先调用已安装 Market 的同一脚本；开发环境可回退仓库副本。安装脚本只扩展现有 Market Skill，并备份原文件。没有建立第二个完整市场研究系统。
- 研究字段含原始出处分组、来源日期、快照、事实/推断/观点/计划、数值口径、反证、关系和真实产物引用。资历核验、社会热度与事实支持分开；检查器不鉴定其真实性。
- 三种原生可编辑图式：证据关系图、同维度矩阵、角色泳道。关系标类型与来源，假设用虚线，因果须写依据。泳道分完成/计划/未知。图文快报最多5页含封面，单独封面通过 external_cover_pages 纳入计数。
- 已选 A 折耳坐猫、B 猫团均保留；从已选设计生成透明素材，逐篇指定讲解/提问/核验和目标元素，不设永久主副角色，不替代真人经历或实验。
- 主 Skill、VOICE、栏目配置与编辑规则接入统一规范；本地 canonical HTML 入口也已接续。Market 的研究规则保持原有能力，按单条问题缩小范围。封面仍接既有 nia-xhs-cover，未宣称重做全部封面。
- renderer 可消费 research_bundle 并阻止失败或栏目不符的交接；release-check 声明 research_schema_version:1.0 时要求 research_bundle，通过仍不代替编辑审查。既有历史交接兼容。

## 实际执行与核验

本轮通过已配置服务实际调用 `claude-fable-5-2` 四次，提供端、修订版、图式组件和编辑规范均有模型回执。总模型费 $0.53336205；图片生成费用未知。回执见 [model receipts](../skills/xiaohongshu/nia-content-production/evals/research-upgrade-model-receipts.json)。模型返回后，本地审查修正了计划/观察阶段判断、缺失URL/畸形引用、旧表格校验冲突、截断样式、小字号与画布溢出，并将关系卡片改为连接实际节点的 SVG 图。

自动回归36项通过。三张1080×1440正文验版均经真实 Chromium 导出，270/320/375/414/768/1280/1440/1920八档宽度无水平溢出，文本无画布越界、猫图加载成功；三张实际截图均已查看。见 [browser QA](../skills/xiaohongshu/nia-content-production/evals/research-upgrade-browser-qa.json)。Skill frontmatter 检查通过。

## 参考与交付边界

两条指定 X 原文已读取，另检查三个源项目说明；学习记录见 [reference learning](../skills/xiaohongshu/nia-content-production/references/x-learning-2026-12-03.md)。原文全文、私照和凭证不进入公开仓库。作者资历与收益未独立核验，浏览量不等于点赞量。未采纳固定算法权重、复制内容或伪造互动。

可运行样例在 `nia-content-production/examples/research-upgrade/`。三份各一张正文验版分别用于关系图、栏目决策矩阵和本轮实作泳道。它们不是完整待发布稿，也不是同题三发；旧帖未包装为新热点。真实新闻/论文研究可使用同一交接，但本轮不声称已经复测外部五类工具的组合效果。

作品交付和本地复用已具备可查产物；读者是否理解得更快、账号传播/关注变化、同等质量下的人工净节时和个人职业收益仍待验证。本轮无可比人工基线，不用 Skill 数或调用量代替效果。
