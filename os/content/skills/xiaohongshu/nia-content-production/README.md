# NIA Content Production

状态：工程迁移草稿。没有将 RC6 改名为正式版；RC6 原始工程包与历史 40 项回归套件尚未找到。

调用 `$nia-content-production`，或继续说“按我的 Content OS 做一期内容”。唯一入口由模型读取模块，CLI 只提供真实路径分流和技术校验；没有声称命令本身自动完成研究、写稿或剪辑。

现有收件箱、Topic Gate、HTML、视频 Skill 保留。NiaOS 标准安装位置为 `os/content/skills/xiaohongshu/nia-content-production/`；当前 Codex 入口是否指向它，以 evals/install-verification.json 的实际记录为准。

```sh
python3 scripts/install_local.py --sync-html-brand
python3 scripts/control.py route --input-kind topic --series explain
python3 scripts/control.py dependency-inventory
python3 -m unittest discover -s tests -v
python3 scripts/control.py evidence-check --manifest benchmarks/hfe/release-manifest.json
python3 scripts/control.py release-check --manifest benchmarks/hfe/release-manifest.json
```

最后两条对当前未完成发布验收的 HFE 必须返回非零，不应为让测试变绿而删除缺口。独立审核的 reviewer、证据文件和 human_confirmation 都是外部记录；脚本不能证明记录人的真实身份，也不自动发布。

2026-11-30：HFE 已依据用户《Nia 审美》重做八页，冷白灰黑、中性无衬线、局部冷粉；主稿为 [hfe.html](benchmarks/hfe/hfe.html)，完整口播、研究与拍摄 Brief 在 benchmarks/hfe。三家引擎每家两页的实际 HTML 在 designs，逐页截图在 renders。它们保留为早期方向比较记录；旧深色 A 稿已被用户否决，不再当作当前品牌方案。例图来自官方论文，论文说明大部分多模态测试图由模型生成；真实的是论文证据，不能宣传成真人摄影或本人实验。

源码同步到公开 GitHub；许可未核定的论文位图、包含原图的截图、原始模型输入和私人日志不入库。需要恢复本地证据图时运行 `python3 scripts/fetch_hfe_assets.py`，会下载固定 SHA256 官方 PDF 并用系统 pdftoppm 渲染；PDF 不随源码再分发。真实网络照片可用 `python3 scripts/fetch_context_assets.py` 恢复，作者、日期与许可在 web-image-registry.json。素材许可仍须单独核定。

评测状态、实际费用及未完成事项见 evals/acceptance.md。当前没有真人原片、真人试读、正式成片或增长数据。净节时、业务增量和职业机会变化均待验证。

`edit-plan-check` 静态核对素材引用及所给时长元数据的范围，不自动证明源媒体真实、已授权或已完成剪辑。真实文件、编解码、时长和音画仍需 FFprobe 与成片检查；本次插片另有实跑记录。

三个栏目的共用流程、不同节奏和制作分支见 references/series-workflow.md；CLI 输出的是接续计划，三个完整真人视频仍未端到端验收。`--sync-html-brand` 仅同步两个经审查的历史 HTML 品牌文件，旧字节备份到 Codex skills 根目录的 .nia-content-brand-backups，其余历史 Skill 不改。兼容源在 compat/nia-xhs-interactive-html。

浏览器复现：`python3 scripts/verify_hfe_browser.py` 与 `python3 scripts/verify_hfe_interactions.py`（需 Playwright/Chromium）。截图和报告验证实际布局与交互，不宣称艺术或本人审稿通过。
