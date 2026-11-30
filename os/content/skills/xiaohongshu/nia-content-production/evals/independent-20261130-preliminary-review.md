# 2026-11-30 独立预审

范围：三栏目路由及文档与《Nia 审美》的一致性。未修改产物，未调用生成模型或网络，未验收发布。实际最终 HTML / 新截图待主流程通知后另验。

## 已确认问题

- **FAIL — 默认媒体建议仍被旧文档写成禁止。** `DESIGN.md:117`、`modules/media.md:28/149`、`modules/editorial.md:158` 仍有 “No full HTML / No HTML production”。`adapters/design.md:97–103` 的示例函数对速报及 Build 无条件返回 None；独立提取该函数、给定可用 HTML 引擎后，速报与 Build 均返回 None。它没有用户明确要求 HTML 的覆盖参数。新 JSON 与 series-workflow 明确允许用户覆盖默认形式，但写作/设计模块仍可将用户明确的新 HTML 请求拒绝。应将旧语句限定为默认建议，并给示例路由显式覆盖入口。
- **FAIL — explain 的 HTML 默认状态不一致。** `references/series-profiles.json` 中 explain.media_policy.default_full_html=true，但同一配置 production_profile.html_policy 为“需要时使用横版HTML”，series-workflow 也写“按需横版 HTML”。CLI 直接暴露该 true；机器读者可能把拆解栏目一律制成完整 HTML。应统一机器字段与按需策略。

## 已验证范围

| 范围 | 状态 | 观察 |
|---|---|---|
| 三栏目共用 Gate 与真实性要求 | PASS | 共享 intake、topic-gate、来源核验、作者判断、完整脚本、素材、QA、本人确认与反馈；不从输入类型推断前置审核通过。 |
| 不同制作路径 | PASS | topic 分别进入 news-verification / research / project-evidence；script 分别进入 news-shot-plan / explainer-shot-plan / demo-shot-plan。独立执行全部 21 个输入×栏目组合成功。 |
| 已完成 HTML 接续 | PASS | 三栏目均 visual-capture 起步，不重开 topic-gate 或 research，explicit_html_allowed=true。 |
| 成片接续 | PASS | 三栏目均 independent-video-qa → author-confirmation → publish-feedback。 |
| 新主设计规范与《Nia 审美》 | PASS | 冷白灰黑基底、中性无衬线、#E7CCD9 小面积、稳定单/双列网格、1–2 主角与单处轻微解构一致；历史参考名不覆盖明确规范。 |
| 三项新行为回归 | PASS | 独立实跑通过；不是三个栏目真人制作完成或内容效果证据。 |
| 新终稿 HTML / 两尺寸画面 | UNVERIFIED | 尚未检查，等待生成产物与最新 hash。 |
| 真实剪辑、真人试读、公开许可与发布 | UNVERIFIED / N/A | 本次不作这些批准，也不从路由配置推断完成。 |

证据：route-observations.json、preliminary-results.json、series-tests.txt。源版本绑定见 preliminary-hashes.json。原始风格来源只读于用户的 Obsidian《Nia 审美.md》，未复制进公开工程。
