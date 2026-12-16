# 发布画面输入与导出

先依据editorial-policy.md确定栏目、媒介、标题正文、逐页职责与证据，再运行渲染。配置唯一来源series-html-profiles.json。栏目样例见examples/personal-agent/publication-specs.json；其中速报是无事件模板，Build是计划，不冒充实测。

正文命令：`python3 scripts/render_publication.py --input spec.json --output out/body --medium image`；视频插片可用`--medium video`，画布1080×1920，不是整条视频。图文画布1080×1440。输入：series、phase、pages数组；每页title，按需text、items、rows、image、image_alt、source_url、source_label、sources（多来源的label/url数组）。rows最多4行3列，正文最多240字；更多信息拆页。所有关键内容静态可见。原始位图本地嵌入，不伪造UI。

封面由同级nia-xhs-cover生成并计入总张数第1张。可按相同输出目录隔离cover与body，避免manifest互相覆盖。对外张数=1封面+正文页数；4/6/5为当前起始样例，不是所有选题的强制页数。

导出正文：`python3 ../nia-xhs-cover/scripts/export_cover.py --directory out/body --kind publication`（从Skill根目录运行；同级封面Skill须已安装）。浏览器实际导出page-NN.png及thumbnail-NN.png、browser-qa.json。图片无加载错误、文本不溢出、无水平滚动才更新技术状态；没有编辑终审或业务数据，不得宣称可发布或效果通过。

私照及私密输入默认仅本地保存。source_url可证明引用来源，不能证明已获得截图再分发权。无图时优先真实文字/对照结构，不画假界面。需要人物改造交imagegen；原生HTML排版只引用原始图片，不改写人物像素。

正文manifest的contains_embedded_local_images标出是否嵌入本地图像；即使HTML可离线加载，也不代表可公开分发。原图路径应来自用户明确选择的素材，外部JSON应先核对路径。图文与视频画幅从medium和最终canvas_height读取，不根据栏目猜测。


## 内容驱动的页面组件

新信息图文优先使用layout，而非统一title/text/items骨架。先读page-logic.md；顶层story包括audience/thesis/promise/evidence_basis，每页page_contract包括question/takeaway/new_information，再提供该layout所需具体内容。支持hero、evidence-map、task-flow、decision、contrast、action-sheet，按主题职责选用，不要求每篇都用六种。所有正文必须可静态阅读。完整可运行的无私照示例见examples/personal-agent/story-spec.json；省略的照片不自动伪造，证据可使用标明出处的官方短摘录。


## 分析图、矩阵和泳道

支持 `evidence-graph`、`comparison-matrix`、`research-swimlane`。可运行输入见 examples/research-upgrade/{surf,explain,build}.json；这些是内部正文验版，不是同题三发或完整发布稿。快报旧帖样页明确不作为新热点。图中论点、关系、来源和注释均为可编辑文字，关系箭头是原生 SVG。

关系图节点使用 id/label/detail/status/source_ids；推断另有 reasoning。关系使用 from/to/type/label/source_ids，因果关系另需 causal_basis；假设使用虚线。来源须有可见 id/label/url。来源 ID 完整不证明来源支持此判断，应由研究审阅逐条核对。

矩阵：columns、rows[{id,criterion,cells:[{text,source_ids}],implication}]，同一维度同口径比较。泳道：stages、lanes[{id,actor,cells:[{action,artifact,status,source_ids}]}]，status 为 done/planned/unknown；dependencies 指向 laneID/stageIndex，用于交接关系，不冒充因果。

速报按账号规范读取 NeoOS 2.0，模板预览可使用已登记候选图。历史输入仍可解析。可选 ip{variant:NeoOS2/A/B,image:本地位图路径,role:guide/question/reviewer,says,target}。target 必须是当前图的节点、行或泳道 ID。两种已选猫图位于 assets/ip，文字与批注在 HTML 内；不把生成 IP 当作证据。无助于理解时省略。

正式制作前完成 Market 的 research-bundle 交接与人工论证审查。顶层若提供 research_bundle 相对路径，渲染会校验其结构并核对栏目；结构失败不能继续。单独封面与正文导出时，正文输入设 external_cover_pages:1，检查器据此合计总页数；封面已在 pages 中则设0。快报按实际输出计数。技术验收不评判内容深度或发布效果。


## 当前发布视觉

省略 `visual_profile` 时，正文默认使用 Nia 编辑视觉。证据图、对照矩阵、泳道、行动页调用柔和编辑组件。其他已有结构保留内容和构图，使用同一套较轻的字体、边线和来源样式。图文与视频插片仍各用原定画幅。显式 `visual_profile: legacy` 用于复现历史正文。独立封面默认使用更新后的编辑视觉。案例档案只用于复盘。

非模板排版前提供 research_bundle。逐页标题对应 role，保留绑定的论点原文，数字及单位对应本页证据。未通过预检时保留文稿和缺项，不启动 HTML 或截图。模板仅供版式测试。
