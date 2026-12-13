# Market → Content 研究交接

这是 Market 的窄交接提供端，不是另一个完整市场研究系统。已有 `market-os-decision-research` 继续负责研究；Content 负责编辑和呈现。单条技术内容按问题选择研究范围，无须机械完成全市场地域矩阵。

共享执行器：`python3 content_handoff.py --input research-bundle.json`。Content 的 `control.py research-check --input 文件` 优先调用已安装 Market 的同一脚本，开发时回退到此文件；不维护第二份校验标准。

协议 `schema_version: "1.0"`：

- 顶层：`series`（surf/explain/build）、`question`、`as_of`、`stage`（research/plan/observed）、非空 `sources` 与 `claims`。
- 来源：`id/url/kind/origin_group/published_at/retrieved_at/limitations`；发布日期未知可为 null，获取时间必须有时区。`kind` 为 official/paper/data/independent_test/expert/social。版本、论文评审状态和方法局限按实际补记。原报告与其转载共用 origin_group，不以网站数冒充独立验证。
- expert/social 补 `author{name,credentials_status,credentials_sources,domain_relevance}`。资历核验、相关领域经验、利益关联和观点支持力度分别判断；仅高赞或自述收益不能变为事实背书。引用专家判断优先独立可核验的相关资历或结果；未核实的作者只作线索或明确归因的待核观点。
- 热度 `engagement` 的 likes/views/comments/bookmarks 分开，可为 null；须有 captured_at/url/provider。数字声明的 `numeric` 包括 value/unit/definition/denominator/period/sample_scope，非比率用明确 not_applicable 分母说明。不得把浏览量写成点赞量。
- 论点：`id/text/kind/status/source_ids/limitations`；kind 为 fact/inference/opinion/plan。推断补 reasoning；核心事实不能为 hypothesis/unverified。保留官方声称 reported，不能自动升级为独立实证。
- 核心论点记录 `counter_search`（searched/found/not_searched），反证用 `counterevidence:{source_ids:[...]}`；未搜索会警告。`independent_required:true` 至少两组原始来源；这只检查标记，不鉴定其真实独立性。
- `relations`：from/to 指论点 ID，type 为 supports/contradicts/enables/constrains/sequence/hypothesis/causes，附 label/source_ids；causes 还须 causal_basis，人工审查研究设计是否足以支持因果。
- `pages`：claim_ids/role/diagram_type（evidence_graph/matrix/swimlane/other）；快报总页数至多5，含封面。正文与独立封面分目录时，合计仍受此约束。
- Build 的计划不能带已核验成果；observed 的 outcome 需 artifact_refs。结构检查不读取或鉴定产物真实性，原件另行核验。

PASS 仅说明结构完整，`publication_ready` 永远为 false。它不证明来源可靠、作者资历、论点属实、研究深度、图片许可或传播效果。审核者仍须阅读原文、核对数据、比较解释并判断哪些证据改变了读者行动。

具体编辑规则见 [Content 交接规范](../../content/skills/xiaohongshu/nia-content-production/references/market-research-handoff.md)。本目录不包含私人研究数据、原文全文或凭证。


## 解释深度交接（2026-12-12）

为AI小红书账号提供深度研究时，除 JSON 结构外，交付可独立阅读的研究备忘录：最重要发现及原文位置、基线和机制依据、证据冲突与竞争解释、谁的何种选择被改变、未知和缺口。多个产品作者说明不算同一效果结论的独立互证；待检验方案不算实测发现。Content 先形成完整解释稿，再将论点映射到页面；参见 [本地编辑深度标准](../../content/skills/xiaohongshu/nia-content-production/references/editorial-depth-standard.md)。结构检查不证明研究或审查已执行。
