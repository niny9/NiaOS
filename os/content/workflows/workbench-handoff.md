# Content OS 跨工作台交接

基线为 NiaOS 的 main 分支。跨工作台接续时，从 [Content OS 主入口](../skills/content-os/SKILL.md) 确定账号、渠道和现有产物，再进入 [生产路线](skill-integration.md)。仓库的 [统一注册表](../skill-registry.json) 记录自有源码、兼容别名与外部 Provider。注册通过说明入口可定位。

## 另一工作台的接续位置

| 手里的资产 | 仓库里的归口 |
| --- | --- |
| 公用制作与渠道 Skill | [skills](../skills/) 下按小红书、视频、播客、微信归档，入口和别名写入注册表 |
| AI 账号栏目的选题、媒介、审美和复盘 | [小红书渠道](../accounts/nia-ai/channels/xiaohongshu/README.md)，通用内容留给公用 Skill |
| 已批准的账号 IP 资产及规范 | [NeoOS IP 2.0 规范](../accounts/nia-ai/ip/README.md)；精灵或参考图另按具体使用场景提供。历史 A/B 猫图保留在样例中 |
| 研究交接 | [Market OS 内容研究桥](../../market/content-research/bridge.md)，内容接口由 [Market 研究交接](../skills/xiaohongshu/nia-content-production/references/market-research-handoff.md) 接续 |
| 视频运行时与制作物 | [runtime](../runtime/) 和视频 Skill。音乐、音色、原片与素材库在实际工作台提供 |
| 可复跑内容与证据 | [小红书四组可重跑输入](../accounts/nia-ai/channels/xiaohongshu/acceptance/2026-12-13-replay/README.md)，以及同级验收记录 |
| 模型、外部插件和发布连接 | Fable 5.2 与外部 Provider 使用工作台的现有授权配置。账号凭证、私有原始材料、运行数据库和个人素材留本地 |

归并散落资产时，按账号和渠道核对现有入口，先比对同名版本与使用者。自有逻辑合到对应 Skill，兼容调用登记为别名，第三方执行能力登记为 Provider。样例保留原始证据、作者取舍、审核状态和可复跑输入。复用已有渲染与发布流程，并保留已发生的用户退回记录。

## 从仓库根目录验证

    python3 os/content/scripts/skill_registry.py --check
    python3 os/content/scripts/skill_registry.py --workflow xiaohongshu
    python3 os/content/scripts/skill_registry.py --workflow video
    python3 os/content/scripts/skill_registry.py --resolve nia-xhs-html
    python3 -m unittest discover -s os/content/skills/xiaohongshu/nia-content-production/tests -q

内容执行使用配置好的 Claude CLI，走 os/content/scripts/run_fable.py，核对实际回执中的 claude-fable-5-2。Python 可生成 HTML。需要导出 PNG 时，工作台需有 Python Playwright 和 Chromium。跨渠道发布接实际授权和账号实例。

已有速报周末版、三栏端到端验收、读者任务、编辑视觉、统一注册入口与已批准的 NeoOS IP 2.0 规范均在 main 历史中。带授权的真实业务素材、已登录连接和原始运行目录需要独立接续。
