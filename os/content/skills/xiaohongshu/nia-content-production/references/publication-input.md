# 发布画面输入与导出
+
+先依据editorial-policy.md确定栏目、媒介、标题正文、逐页职责与证据，再运行渲染。配置唯一来源series-html-profiles.json。栏目样例见examples/personal-agent/publication-specs.json；其中速报是无事件模板，Build是计划，不冒充实测。
+
+正文命令：`python3 scripts/render_publication.py --input spec.json --output out/body --medium image`；视频插片可用`--medium video`，画布1080×1920，不是整条视频。图文画布1080×1440。输入：series、phase、pages数组；每页title，按需text、items、rows、image、image_alt、source_url、source_label、sources（多来源的label/url数组）。rows最多4行3列，正文最多240字；更多信息拆页。所有关键内容静态可见。原始位图本地嵌入，不伪造UI。
+
+封面由同级nia-xhs-cover生成并计入总张数第1张。可按相同输出目录隔离cover与body，避免manifest互相覆盖。对外张数=1封面+正文页数；4/6/5为当前起始样例，不是所有选题的强制页数。
+
+导出正文：`python3 ../nia-xhs-cover/scripts/export_cover.py --directory out/body --kind publication`（从Skill根目录运行；同级封面Skill须已安装）。浏览器实际导出page-NN.png及thumbnail-NN.png、browser-qa.json。图片无加载错误、文本不溢出、无水平滚动才更新技术状态；没有编辑终审或业务数据，不得宣称可发布或效果通过。
+
+私照及私密输入默认仅本地保存。source_url可证明引用来源，不能证明已获得截图再分发权。无图时优先真实文字/对照结构，不画假界面。需要人物改造交imagegen；原生HTML排版只引用原始图片，不改写人物像素。
+
正文manifest的contains_embedded_local_images标出是否嵌入本地图像；即使HTML可离线加载，也不代表可公开分发。原图路径应来自用户明确选择的素材，外部JSON应先核对路径。图文与视频画幅从medium和最终canvas_height读取，不根据栏目猜测。


## 内容驱动的页面组件

新信息图文优先使用layout，而非统一title/text/items骨架。先读page-logic.md；顶层story包括audience/thesis/promise/evidence_basis，每页page_contract包括question/takeaway/new_information，再提供该layout所需具体内容。支持hero、evidence-map、task-flow、decision、contrast、action-sheet，按主题职责选用，不要求每篇都用六种。所有正文必须可静态阅读。完整可运行的无私照示例见examples/personal-agent/story-spec.json；省略的照片不自动伪造，证据可使用标明出处的官方短摘录。
