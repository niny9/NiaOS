# NIA Content OS

从 [Content OS 主入口](skills/content-os/SKILL.md) 按账号、渠道与当前材料接续。小红书、商单、视频、播客、公众号与共享制作均有独立工作流。内容生产使用 Fable 5.2，并核对模型回执。

- [跨工作台接续与资产归口](workflows/workbench-handoff.md)
- [生产路线与模型命令](workflows/skill-integration.md)
- [统一能力清单](skill-registry.json)
- [制作流程和交接](workflows/production.md)
- [兼容目录与历史入口](skills/catalog.json)

从仓库根目录验证：

```sh
python3 os/content/skills/xiaohongshu/nia-content-production/scripts/control.py route --input-kind html --series explain
python3 os/content/skills/xiaohongshu/nia-content-production/scripts/control.py dependency-inventory
python3 -m unittest discover -s os/content/skills/xiaohongshu/nia-content-production/tests -v
```

将自有 Skill 目录注册到本机助手时，使用 `skills/catalog.json` 中的 `bundled` 路径。保留本地账号配置和素材目录。安装外部工具后再执行需要该工具的阶段。

## 小红书账号的制作规则

截至 2026-12-13，可从仓库复跑三栏目图文和速报周末版；正式发布和内容表现仍待作者选稿后记录。当前已实现的三栏目制作与 HTML 能力，归属于 **AI 小红书账号的小红书渠道**，不能代表 Content OS 所有账号和渠道。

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
| 可复跑案例 | 速报周末版 8 张，首次三栏目端到端案例合计 14 张 | 首次三栏由用户退回；周末版完成图文交付和技术验收，待作者反馈 |
| 完整成片 | 真人原片、剪辑、音画和本人观看验收依具体任务完成 | 三栏目端到端完整视频尚未全部验收 |
| 发布与业务效果 | 作者保留最终取舍与发布决定 | 没有本轮真实传播、关注增长或净节时的可比数据 |

## 共用能力与渠道规则

研究核验、原始证据、作者判断与许可要求可作为 Content OS 的共用能力。三栏的封面、标题正文、图文张数/视频时长、画幅、IP安排、账号定位、发布容量和指标，属于此账号的小红书渠道规则；其他账号/渠道需另行适配。

生产按已有材料接续：选题与证据判断 → Market研究或本人过程证据 → 作者判断 → 栏目和媒介决策 → 完整内容 → 逐页/镜头职责 → 封面与画面 → 技术及内容审查 → 本人确认 → 发布反馈。已有HTML和成片不强制重开题。

深度返修先补具体主题事实、独立来源、作用机制、竞争解释、反证、成立条件与读者行动；Build补本人原判断、AI介入、修正、产物使用和观察。增加图节点、图式或IP不能替代这些工作。

## 入口与记录

- 主入口：[nia-content-production](skills/xiaohongshu/nia-content-production/SKILL.md)。
- 渠道配置：[series-profiles.json](skills/xiaohongshu/nia-content-production/references/series-profiles.json)，route返回账号、渠道和栏目归属。
- 当前交接：[可复跑的四组图文输入](accounts/nia-ai/channels/xiaohongshu/acceptance/2026-12-13-replay/README.md)。
- 历史整合：[研究与结构升级记录](workflows/research-upgrade-2026-12-03.md)；[简洁结构样例](skills/xiaohongshu/nia-content-production/examples/research-upgrade/)。
- 后续制作规则：[分析与编辑](skills/xiaohongshu/nia-content-production/references/analysis-editorial.md)、[研究交接](skills/xiaohongshu/nia-content-production/references/market-research-handoff.md)、[逐页任务](skills/xiaohongshu/nia-content-production/references/page-logic.md)。
- 历史案例：[HFE及早期栏目样例](skills/xiaohongshu/nia-content-production/examples/series-html/README.md)、[Personal Agent](skills/xiaohongshu/nia-content-production/examples/personal-agent/personal-agent-case.md)。它们不作为所有新选题的默认内容。

公开仓库仅保存可复用工程、经过筛选的样例和不含凭证的验证记录。私照、私人日志、原始全文及未授权研究图片保留本地。技术通过、用户允许归档、内容深度通过和发布效果分别记录，不能互相替代。
