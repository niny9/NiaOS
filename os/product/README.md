# Product OS

管理产品与副业的计划、交付、证据、经营结果和运行状态。当前接入NEXIS统一进度监控。

## NEXIS统一监控

入口：[nexis-ops/SKILL.md](skills/nexis-ops/SKILL.md)。调用示例：“检查NEXIS整体进度”“整理本周会前稿”“核对周月任务衔接与失败恢复”。

- 月目标 → 周任务 → 成员交证 → 会前进度快照 → 最终冻结与权益 → 月度复盘。
- 保留六个触发点：周日17:00提醒、19:30会前稿、24:00冻结；周一00:00生成；月末18:30复盘、每月1日12:00发布。全部北京时间。
- 有明确来源的新周计划继续发布，上周缺证与权益待结分别追踪。
- 区分SUCCESS、PARTIAL、BLOCKED、WAITING、FAILED和有原因的NOOP；会话结束不当业务成功。
- 本机执行锁、证据回执、重复检查、原周期恢复、有限瞬态重试及人工解锁留痕。
- 分别观察交付、实际使用、正式发布、需求、付款、净回款与履约；缺数据保持未知。

## 组成

- `skills/nexis-ops/references/`：周月规则、结果契约、权益边界、本地来源配置示例。
- `skills/nexis-ops/scripts/ops.py`：周期、执行权和业务回执工具，不调用飞书。
- `skills/nexis-ops/scripts/fallback.py`：既有Codex任务的Claude Code兜底适配器，需要单独配置本地身份、路径和运行环境。
- `skills/nexis-ops/tests/`：22项隔离测试，只用虚拟数据。

## 本地接入

公开包不含实际团队成员、飞书内部标识、凭证、权益份额或运行记录。复制`references/sources.example.json`到仓库外的私有位置，填入已授权来源，通过`NEXIS_LOCAL_SOURCES`指向它，执行者读取核对后才能进行真实业务操作。脚本所需环境变量见sources.md；未配置身份则兜底拒绝执行。

保留已安装Skill与现有自动化的本机配置；不要把公开示例直接覆盖到正在运行的身份配置。复制或上传本包不自动安装、启动任务、发送群消息或写权益。

```bash
python3 -m unittest discover -s os/product/skills/nexis-ops/tests -v
python3 os/product/skills/nexis-ops/scripts/ops.py period --id nexus --due 2026-11-16T00:00:00+08:00
```

已通过22项本地测试与Skill结构检查。真实调度、后台持续运行、线上权限及经营效果仍需在线核验；本机锁不替代远端事务。
