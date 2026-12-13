# 2026-12-13 小红书可复跑样例

| 样例 | 所含输入 | 实际状态 |
| --- | --- | --- |
| [AI 冲浪速报周末版](surf-weekend/issue.json) | 8 张、发稿文案、六条信源和批注 | 最新速报。归档版证据图按原文重绘，可离线复跑。原交付版的两张官方图仍由原稿工作台保存 |
| [单题速报](surf/publication.json) | 4 张、封面输入、周报换模正文与研究交接 | 三栏首次端到端验收。用户判定内容质量未达标，留作历史 |
| [文科生拆 AI](explain/publication.json) | 5 张、封面输入、面试演练与出镜稿 | 同上，图文和口播样稿 |
| [Build in Public](build/publication.json) | 5 张、实作截图、泳道、工作流卡和复跑结果 | 同上，记录同机换目录的复现边界 |

[16 题分流](routing.md) · [脱敏模型回执摘要](model-receipts.json) · [首次验收](../2026-12-13.md) · [干净检出复跑记录](replay-verification.json)

以下命令从仓库根目录运行。各组输出写到独立目录，便于和输入一起迁移。

```sh
skill=os/content/skills/xiaohongshu/nia-content-production
cover=os/content/skills/xiaohongshu/nia-xhs-cover
replay=os/content/accounts/nia-ai/channels/xiaohongshu/acceptance/2026-12-13-replay
target=/tmp/nia-content-replay
python3 "$skill/scripts/render_surf_digest.py" --input "$replay/surf-weekend/issue.json" --output "$target/surf-weekend"
python3 "$cover/scripts/export_cover.py" --directory "$target/surf-weekend" --kind publication
for lane in surf explain build; do
  python3 "$skill/scripts/render_publication.py" --input "$replay/$lane/publication.json" --output "$target/$lane/body"
  python3 "$cover/scripts/render_cover.py" --input "$replay/$lane/cover-spec.json" --output "$target/$lane/cover"
  python3 "$cover/scripts/export_cover.py" --directory "$target/$lane/body" --kind publication
  python3 "$cover/scripts/export_cover.py" --directory "$target/$lane/cover" --kind cover
done
```

三栏归档保留当时的封面输入，由当前封面 Skill 渲染。原验收包的局部排版调整与发布成品保存在原工作台。归档样稿供接续和验证，尚无平台发布与业务效果记录。
