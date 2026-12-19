# AI 冲浪速报刊物流程

适用场景是一组近期公开更新能共同回答一个具体的读者问题。篇幅由通过核验的报道决定。单题速报沿用原有研究与正文入口。

1. 用 Market 原文交接核发布时间、产品范围、版本、数值单位、可用条件、信源角色和反证。每条有可追溯证据，挑够有编辑价值的事件才用周末版。日期仅保留在研究记录里。发迟了重新核对。
2. 本地先审完整笔记。需要质疑选题时，仅向 Fable 5.2 提交公开材料名称。封面只承诺一个读者问题。目录按工作任务写短标题、理由、发布方与目标图页。新闻页分为事实陈述、适用范围、署名判断。发布日和当前可用状态分别检查。
3. 证据区优先官方画面、短幅发布截图或据原文绘制的统计、流程、条件对照。只为报道所需保留图面，署名并链回原文。自制图注明重绘。证据区的数字和正文适用范围使用同一口径。
4. 仅使用当前账号登记的 NeoOS 2.0。review_only 为 true 时可以使用待审图。缺少原图时保留文字批注。
5. 用 270 × 360 验证钩子和跳读入口，用 1080 × 1440 验证完整事实、配图和批注。检查每张 PNG 与正文链接，组成按序发布包。以同账号同栏目图文的实际阅读、收藏、关注与可识别的任务评论回收 24 小时及 7 天表现。万赞是编辑目标，数据采集后才能确认达到多少。

## 单题稿交接

同一任务目录内，research-bundle.json 保存来源、主张和反证，post.json 保存全文，layout-copy.json 按页保存 section 与 lines。decision.json 分别记录 reader_question、alternative、decision、failure_signal、outcome 和 source_limit。禁止把拟议实验写成结果。页面按内容分段，日期留在证据层，不加反复署名。

运行 `python3 scripts/surf_review.py review "$TASK" "$DEAI" personal_nia_ai xhs notes`。DEAI 指向版本锁定的 deai.py。五项本地复核分别检查论据、语言、决策、读者测试和完整文稿。全文检查使用已安装的 deai.py 和词表，词表变化只重跑全文检查。记录 copy_id，改样式或换规则不会自动解除同一正文的退修要求。仍需原生产流程全文校验和编辑逐项查证，任何一项失败都退回正文。发布、回采和视觉确认沿用工作台权限。

用 feedback.json 的 revision 和 items 关联被反馈版本。每项绑定 scope、revision、source_ref、question 和 kind。owner_edit 退回修订，reader_question 只触发外部核查，performance 需真实 published_id、window（24h 或 7d）、reads、saves、follows。follow-up.json 只列后续动作，不自动选题。

## 输入与运行

输入 issue.json 顶层字段为 date（ISO 中国日期）、date_label、window、title、headline（两行）、deck、tags、cover_note、index_deck、index_note 和 stories。每则的 product、category、date、publisher、tone（rose、apricot、sage）、headline（两行）、deck、menu、menu_deck、fact、limit、note、footer 和 sources（label、url）用于排版。figure 要有 credit，可以用同级素材路径 image 加 alt，也可以用 value、unit 和 panels（含 name 和 detail）绘制原文证据。两者同页时会左右并排。来源须为公开 HTTPS 链接。

从主生产 Skill 目录运行。

    python3 scripts/render_surf_digest.py --input issue.json --output render
    python3 ../nia-xhs-cover/scripts/export_cover.py --kind publication --directory render

产物为独立 HTML、按序 PNG、缩略图和技术验收报告。作者选稿、真图使用范围和实际发布在渠道验收时执行。

合辑的每条报道都要附一手资料和独立来源。每个来源填写 url、label、kind、origin_group、locator 和 summary。一手公告用 official。数字须对应材料摘要，预检通过仍需逐稿审核。

## 单题稿的读者测试

沿用 Nana 拆解中的三项检查。只复用结构，案例流量不能当作本账号的结果。

1. 选题时先记录读者正在做的选择。把普通读者不容易拿到的实操记录、限制或反例写具体。横向可借别的行业讲法，纵向从真实困惑出发。缺独立出处时回研究。
2. 开头让读者看到一项能改变决定的冲突。正文用一条可以照着做的动作回答。每页标出新增的事实、判断或下一步，重复就合并。只有动作顺序或声音改变理解时才建议视频。
3. 将 reader、choice、distinctive、conflict、payoff、counterexample、failure、next_test 和逐页 units（adds、anchor）写入 decision.json 的 reader_test。conflict 逐字落在首屏和正文开头，payoff 在正文和后页兑现。实测标 experiment，observations 逐条提供本地 JSON 文件名 file、sha256、原句 excerpt 与刊出的边界 boundary。JSON 记录 name、instruction、model、answer、observed_at、usage。只在本机复核，不能把材料原文发往模型。
4. 按发布 ID 和 24 小时、7 天窗口分开复盘。缺数不记零，阅读为零不算比率。失败样本在 feedback 条目写 outcome 为 failure，question 记录失败位置和下一轮只改的变量。回查反馈，避免把相关性或一条成功当成因果。原稿与新稿的审核记录不得混用。
