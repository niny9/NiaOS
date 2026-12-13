# NIA Content OS

从 [NIA Content Production](skills/xiaohongshu/nia-content-production/SKILL.md) 进入。用户提供已有选题、稿件、HTML 或视频时，从对应阶段接续。工作流覆盖小红书、视频、品牌合作、播客和公众号。各渠道沿用自己的受众、媒介和交付规则。

- [制作流程和交接](workflows/production.md)
- [能力目录](skills/catalog.json)
- [小红书栏目与制作入口](skills/xiaohongshu/nia-content-production/README.md)

从仓库根目录验证：

```sh
python3 os/content/skills/xiaohongshu/nia-content-production/scripts/control.py route --input-kind html --series explain
python3 os/content/skills/xiaohongshu/nia-content-production/scripts/control.py dependency-inventory
python3 -m unittest discover -s os/content/skills/xiaohongshu/nia-content-production/tests -v
```

将自有 Skill 目录注册到本机助手时，使用 `skills/catalog.json` 中的 `bundled` 路径。保留本地账号配置和素材目录。安装外部工具后再执行需要该工具的阶段。

## 小红书账号的制作规则

截至2026-12-03：可运行的工程迁移版，尚未正式稳定发布。当前已实现的三栏目制作与 HTML 能力，归属于 **AI 小红书账号的小红书渠道**，不能代表 Content OS 所有账号和渠道。

```text
Content OS
└── AI 小红书账号 · Nia | AI Product Builder
    └── 小红书渠道
        ├── AI 冲浪速报
        ├── 文科生拆 AI
        └── Build in Public
```

从 [AI账号 · 小红书渠道](accounts/nia-ai/channels/xiaohongshu/README.md) 查看栏目、生产规范和当前缺口。三者是同一账号同一渠道内的栏目；不默认同题三发，不增加发布配额。

## 当前实现与验收边界

| 层面 | 已实现 | 当前状态 |
| --- | --- | --- |
| 生产入口 | nia-content-production、既有选题 Gate、阶段/媒介路由、封面与视频能力接续 | 可运行；路由只定位和提供配置，不代表已完成制作 |
| 研究交接 | Market 提供来源、论点、数值口径、反证和关系的共享结构检查 | 已接通；结构 PASS 不证明来源真实或分析深入 |
| 小红书画面 | 图文1080×1440、视频插片1080×1920；封面、证据关系图、对照矩阵、泳道和已选A/B猫型 | 工程能力可用，按主题选择结构 |
| 最新三张样页 | 每栏一张简洁结构验版，36项回归、八档宽度浏览器检查通过 | **用户反馈逻辑太浅，内容深度未通过；不是完整待发布稿或内容质量标杆** |
| 完整成片 | 真人原片、剪辑、音画和本人观看验收依具体任务完成 | 三栏目端到端完整视频尚未全部验收 |
| 发布与业务效果 | 作者保留最终取舍与发布决定 | 没有本轮真实传播、关注增长或净节时的可比数据 |

## 共用能力与渠道规则

研究核验、原始证据、作者判断与许可要求可作为 Content OS 的共用能力。三栏的封面、标题正文、图文张数/视频时长、画幅、IP安排、账号定位、发布容量和指标，属于此账号的小红书渠道规则；其他账号/渠道需另行适配。

生产按已有材料接续：选题与证据判断 → Market研究或本人过程证据 → 作者判断 → 栏目和媒介决策 → 完整内容 → 逐页/镜头职责 → 封面与画面 → 技术及内容审查 → 本人确认 → 发布反馈。已有HTML和成片不强制重开题。

深度返修先补具体主题事实、独立来源、作用机制、竞争解释、反证、成立条件与读者行动；Build补本人原判断、AI介入、修正、产物使用和观察。增加图节点、图式或IP不能替代这些工作。

## 入口与记录

- 主入口：[nia-content-production](skills/xiaohongshu/nia-content-production/SKILL.md)。
- 渠道配置：[series-profiles.json](skills/xiaohongshu/nia-content-production/references/series-profiles.json)，route返回账号、渠道和栏目归属。
- 最新整合：[研究与结构升级记录](workflows/research-upgrade-2026-12-03.md)；[简洁结构样例](skills/xiaohongshu/nia-content-production/examples/research-upgrade/)。
- 后续制作规则：[分析与编辑](skills/xiaohongshu/nia-content-production/references/analysis-editorial.md)、[研究交接](skills/xiaohongshu/nia-content-production/references/market-research-handoff.md)、[逐页任务](skills/xiaohongshu/nia-content-production/references/page-logic.md)。
- 历史案例：[HFE及早期栏目样例](skills/xiaohongshu/nia-content-production/examples/series-html/README.md)、[Personal Agent](skills/xiaohongshu/nia-content-production/examples/personal-agent/personal-agent-case.md)。它们不作为所有新选题的默认内容。

公开仓库仅保存可复用工程、经过筛选的样例和不含凭证的验证记录。私照、私人日志、原始全文及未授权研究图片保留本地。技术通过、用户允许归档、内容深度通过和发布效果分别记录，不能互相替代。
