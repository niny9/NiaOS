# 回执、互斥与恢复契约

本地运行根目录 `${NEXIS_OPS_STATE_ROOT}`（可用NEXIS_OPS_STATE_ROOT指定隔离测试目录），每个automation_id+业务周期一份状态。原始资料留飞书；回执仅存ID、版本和核验摘要。

claim在文件互斥锁内原子生成token，执行器必须持有token且check仍有效才可写外部系统。另一执行器看到活动/过期未释放claim均停止，不以2小时超时就假定前执行器已死。旧执行器没有接入此协议时，不宣称已获得全局互斥。

finish只接受同一token和业务周期的结果：

```json
{
  "period": "2026-11-09~2026-11-15",
  "status": "PARTIAL",
  "summary": "5项冻结，2项待核验；权益未写",
  "postconditions": {"all_tasks_frozen": false, "equity_verified": false},
  "evidence": [{"source_id": "record_id", "verification": "读回版本及结果"}],
  "blockers": [{"owner": "Owner", "next_action": "确认两条例外", "check_at": "待负责人确认"}],
  "retryable": false
}
```

状态：SUCCESS仅该阶段所有postconditions为true且有读回证据；PARTIAL有明确成功步骤与未结事项；BLOCKED前置条件缺失；WAITING未到执行/依赖时间；FAILED执行器技术失败；NOOP必须说明reason=ALREADY_VERIFIED（需证据）或NOT_APPLICABLE（需理由），不能以“任务存在”掩盖未通知、未验收。权限/缺证/规则冲突不能retryable=true。

同周期输入未变的SUCCESS不重写；输入变更需要审核差异，历史冻结更正另需批准，不能凭新hash自动改历史。BLOCKED/PARTIAL必须有Owner、下一动作、复查时间；新证据输入到来才允许恢复。WAITING也要复查时间；脚本不会自行创建定时器。失败最多3次瞬态重试，不能自动无限循环。

`ops.py status --id ID --due DUE`只读，返回业务回执或UNVERIFIED。普通Codex task_complete不构成业务回执。旧兜底state的codex_success/cc_noop只视为执行器历史信息。

本脚本验证结构与本机协议，不执行飞书写入、不代核验证据、不实现远端事务。任务完成仍依赖实际读取、写后复读和操作者遵循此Skill。人工解锁过期claim前必须确认原进程已结束并核对远端部分写入；不能直接删锁后重跑。

过期/中断claim释放：人工确认原执行器停止并核对远端后，用 `ops.py release --id ID --due 原DUE --token 原TOKEN --proof PROOF.json` 留痕释放。proof须有executor_stopped=true、remote_state_verified=true、authorization_source（实际用户/负责人的授权ID）及evidence；不得伪造。随后输入摘要必须包含这次远端核对证据，重新claim只续跑未完成步骤。

兜底v2运行键带v2前缀，与旧版按触发周错位的键隔离；保留旧历史，禁止把旧周的尝试次数或成功状态迁入新业务周期。月初承接上月月结时，使用nexis-18与上月末原due，不使用本月1日作为月结due。
