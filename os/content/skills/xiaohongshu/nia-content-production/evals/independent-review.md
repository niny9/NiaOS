# 独立验收记录 — 2026-11-29

复查对象：`/Users/niny/NiaOS/os/content/skills/xiaohongshu/nia-content-production`。本次仅做本地只读审查，未修改已安装产物，未调用网络、生成模型或发布服务。临时合成夹具与原 PDF 本地渲染在本目录。没有将生成者自评作为质量证据。

本轮发现的四项具体问题均已修正，复查范围内没有剩余的已确认技术阻塞。此结论限于迁移草稿与录制物料，不是公开发布或独立艺术终审通过。

| 范围 | 状态 | 独立观察 |
|---|---|---|
| 已完成 HTML 接续录制物料 | PASS | route 返回 visual-capture、既有 HTML Skill 路径，无缺失依赖；上下游指令保留既有选题与页面。已给出仅复用 page1–page6、稿件及 Brief 的临时交接文件，没有新建选题。 |
| 必需 voice=UNVERIFIED 门禁 | PASS | 即使合成 human_confirmation=true，实跑仍返回 exit 1、overall FAIL、顶层 publishable=false。 |
| 同名生成者自审拦截 | PASS | generator 与 reviewer 完全同名的夹具实跑被拦截；CLI 仍不具备真实身份鉴定能力。 |
| 综合 publishable 一致性 | PASS | 初轮 checksum FAIL 却嵌套 publishable=true 已修正；现 CLI 唯一顶层 publishable=false、technical_gate_passed=false，review 子门禁改用独立字段。 |
| HFE 核心事实与原图真实性 | PASS | 对照原始文本及独立渲染的 PDF 第 2/9 页，544/136、每提示六次、四变体×四次、92.4%±4.3pp、pass@1 97.8%、无工具单轮设置、73% 错误答案分母及局限均匹配。霓虹图及参考颜色、表格指标与原 PDF 一致。 |
| 来源与效果表述 | PASS | 已看稿件与 HTML 区分论文结果、假设订票案例和未实测建议，未发现虚构本人跑分或节时率。 |
| 两尺寸已修改画面与版本绑定 | PASS | 初轮已看全部六张 1440 原图及 1280 第 2/6 页；修正后重新看两尺寸第 2/6 页，左右安全边距恢复，表头/92.4% 可读，来源链接与导航分离，末页文本匹配现 HTML。12 条页面 QA 的源 SHA256 均与独立计算值匹配。 |
| 程序回归 | PASS | 独立运行 12 项合成行为测试通过；不是模型效果或业务实验。 |
| 完整口播先行 | PASS | 技能规定及完整七段稿、拆页映射可见。历史生成顺序、真人自然试读仍 UNVERIFIED。 |
| 十篇其他研究的全部细节、历史兼容全链路 | UNVERIFIED | 未扩展到网络核验或真实剪辑；不从本次局部路由测试推断全链路有效。 |
| 公开位图许可、真人试读、正式成片与艺术终审 | UNVERIFIED | 实际 release-manifest 再跑仍因 unknown 许可及外审状态被阻断；overall FAIL、publishable=false 符合当前状态。 |
| 正式稳定版或公开发布 | N/A | 本次没有此请求，也没有给出该批准。 |

当前 HTML SHA256：`39948320993959b1a340ba72c28570de119c64ebe9bbaa7edf42098248319261`。

修正位置：`scripts/control.py:665–673` 的综合门禁；`benchmarks/hfe/hfe.html:346` 的 stage 居中与表格局部展示、`:402–410` 的上下文说明；两尺寸截图及 `final-browser-qa.json` 已重新生成。

初轮可复现问题保存在 `initial-findings.md` 与 `before-fix-hashes.json`；修正后门禁输出为 `after-fix-forward-results.json`，当前产物哈希为 `after-fix-hashes.json`。原始 PDF 的本地独立渲染为 `primary-page-02.png`、`primary-page-09.png`。已有 HTML 的前向交接演练为 `finished-html-forward-output.json`。

主审范围说明：原始任务包含正式版建设目标；本次局部审查完成不等于整体目标达成，正式版与发布仍等待未验证项完成。
