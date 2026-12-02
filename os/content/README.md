# NIA Content OS

状态截至 2026-12-01：**可运行的工程迁移版，尚未进入正式稳定发布。**

当前系统已经把主入口、栏目配置、阶段路由、交互 HTML 与工程验收串在一起；它能判断当前材料应接续到哪一步，并调用现有内容能力。路由器不是自动写稿、剪辑、发布的后台任务执行器。

## 系统实现到哪一层

| 层 | 当前实现 | 状态 |
| --- | --- | --- |
| 主入口 | `nia-content-production` 维护当前内容任务，并连接既有 Topic Gate、HTML、视频制作能力 | 可用；Codex 本地安装已核对 |
| 内容路由 | `scripts/control.py route` 按材料类型和栏目返回下一阶段、剩余阶段、依赖 Skill 与栏目配置 | 可运行；行为回归 4 项通过 |
| 栏目架构 | AI 冲浪速报、文科生拆 AI、Build in Public 有各自的制作分支，共享事实核验、作者确认与反馈门槛 | 已配置；不把三个栏目做成同一模板 |
| HTML 制作 | HTML 路由除接续 `visual-capture` 外，还返回每个栏目的画幅、宏结构、媒体和交互规则 | 已实现；两个新样稿完成 14 组视口浏览器验收 |
| 内容案例 | HFE 拆解有研究、口播、交互 HTML 与拍摄物料；速报和 Build 各有一个真实证据驱动的 HTML 案例 | 可复查；不等于已发布或完成真人视频 |
| 视频制作闭环 | 缺少三个栏目各自完整的真人原片、成片、字幕/音画核验和最终观看验收 | 未完成 |
| 发布与效果 | 本系统不代替作者确认或发布；没有发布后受众、增长或业务增量数据 | 未验证 |

## 共同流程与栏目差异

共同主流程：承接已有材料 → 选题 Gate → 来源核验 → 作者判断 → 完整脚本 → 素材盘点 → 栏目制作 → 独立 QA → 本人确认 → 发布反馈。

共同流程保证证据与确认要求一致；制作阶段按内容目的分支：

- **AI 冲浪速报**：消息时间与原始来源 → 一个变化 → 数字读法 → 作者判断与不确定性。用户需要 HTML 时采用手机竖屏单页简报。
- **文科生拆 AI**：原始证据 → 机制或统计口径 → 反例 → 适用边界。HFE 案例采用横版证据讲解与有限样本交互。
- **Build in Public**：真实产物 → 原始判断 → 迭代与返工 → 验收证据 → 已知结果和未知结果。HTML 首屏展示产物，过程作为项目档案。

品牌基底一致，按《Nia 审美》使用冷白灰黑、中性无衬线和少量灰冷粉；每栏改变的是信息结构、画幅和交互，不是换成三个互不相关的品牌。

## 尚未宣称完成的事项

- 没有把迁移草稿改称 RC6 正式版；原始 RC6 包和历史 40 项回归套件没有找到。
- 三个栏目完整真人视频制作尚未端到端验收；浏览器 QA 不能替代试读、录制、剪辑与成片观看。
- 没有独立艺术终审、真实受众理解实验、平台发布或增长效果数据。
- HFE 研究报告的全量细节复核、部分外部依赖与素材公开许可仍按各自记录标记；模型输出、代码测试不能替代这些证据。
- 作者本人仍负责选题取舍、最终确认与发布决定。

## 入口与复查

从 Nia Content Production 主入口接续工作；它读取当前阶段及真实依赖，不强制重跑已经完成的内容。仓库根目录下可检查路由：

```sh
python3 os/content/skills/xiaohongshu/nia-content-production/scripts/control.py route --input-kind html --series surf
python3 os/content/skills/xiaohongshu/nia-content-production/scripts/control.py route --input-kind html --series explain
python3 os/content/skills/xiaohongshu/nia-content-production/scripts/control.py route --input-kind html --series build
```

栏目案例见 [series-html](skills/xiaohongshu/nia-content-production/examples/series-html/README.md)。可运行迁移源与行为测试位于 [nia-content-production](skills/xiaohongshu/nia-content-production/README.md)；具体发布门槛和历史缺口见其 `evals/acceptance.md`。

仓库发布的是可复用工程与经过筛选的案例，不包括本地凭证、私人日志、模型费用明细或未授权的原始研究图片。案例页的车站照片保留独立的 CC BY-SA 4.0 署名与许可说明。


2026-12-02：新增 [制作前编辑决策](skills/xiaohongshu/nia-content-production/references/editorial-policy.md) 与 [Personal Agent内容规格](skills/xiaohongshu/nia-content-production/examples/personal-agent/personal-agent-case.md)。支持图文/视频媒介分流；标题、正文、页数、镜头与指标先于新HTML。该案例为公开资料分析与未实测的计划，尚无完整图文导出、个人Agent实测或发布效果；两张真人封面试稿仅本地保留。


2026-12-02补齐：[独立封面Skill](skills/xiaohongshu/nia-xhs-cover/SKILL.md)已接入主入口；封面可编辑HTML/PNG/缩略图和三栏正文渲染器已运行验证。发布画面按[媒介配置](skills/xiaohongshu/nia-content-production/references/series-html-profiles.json)选择图文1080×1440、视频插片1080×1920、显式档案1440×900。三栏示例输入在[publication-specs.json](skills/xiaohongshu/nia-content-production/examples/personal-agent/publication-specs.json)，不含私照。11项行为回归通过；实际本地导出15张图文和1张视频插片，但私人封面结果不上传此仓库。内容发布和增长效果仍未验证。


页面逻辑返修（2026-12-02）：新图文先按[每页阅读任务](skills/xiaohongshu/nia-content-production/references/page-logic.md)组织具体主题、同一任务、证据和选择，再选页面组件；不再默认用标题加通用列表填页。Personal Agent新版[逐页逻辑](skills/xiaohongshu/nia-content-production/examples/personal-agent/page-outline.md)与[可运行文字样例](skills/xiaohongshu/nia-content-production/examples/personal-agent/story-spec.json)已加入。无新事件/本人过程时，不强行生成速报和Build发布页。
