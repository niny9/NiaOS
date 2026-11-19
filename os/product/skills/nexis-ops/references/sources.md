# 本地事实源配置（不公开实际值）

运行环境使用北京时间Asia/Shanghai。实际成员、飞书Base/表/视图/群ID、应用ID、历史资格和权益政策从本地配置与授权来源读取；本公开包不携带这些值。未配置或来源不完整时只能只读演示，实际运行标BLOCKED。

- 在仓库外准备私有配置，结构参考sources.example.json。通过NEXIS_LOCAL_SOURCES指向该文件，执行前由操作者读取并验证；凭证始终由本地飞书授权管理，不放入此文件或Git。
- 唯一访问身份与包装入口从本地配置获取；禁止自动改用其他bot或用户身份。按需读取lark-shared、lark-base、lark-doc、lark-im。
- 周任务、进度、月目标、权益、决策、视图、表单和看板均需按真实schema核对；表单属于进度表，不属于权益表。全部分页、revision、创建时间与截止前历史版本必须完整。
- 来源优先级：用户最新明确指令 > 有来源的会议待办/指派 > 同场逐字记录 > 会议总结 > 经负责人或原指派人确认的会后变更 > 既有月计划。普通讨论不覆盖承诺。
- roster按季度、成员资格生效日和明确变更读取；待补证不能自动排除成员，别名、空状态和历史成员变更不能猜测。阶段验收日、自然周期与实际截止日分别保存。
- 历史排期仅说明最后核验规模，不当作当前完成量。旧基准及旧分工不能覆盖最新确认计划，不猜经营字段映射。

脚本使用环境变量配置执行路径：NEXIS_WORKSPACE_ROOT、NEXIS_CODEX_HOME、NEXIS_PROFILE_ROOT、NEXIS_LARK_CLI、NEXIS_LARK_WRAPPER、NEXIS_CLAUDE_BIN、NEXIS_SKILL_ROOT、NEXIS_EXPECTED_APP_ID、NEXIS_CHAT_ID；运行回执可由NEXIS_OPS_STATE_ROOT指定。真实值不进入仓库。
