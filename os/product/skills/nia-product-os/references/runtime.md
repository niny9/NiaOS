# 本地运行与格式

Python 3.10+，仅标准库，不需网络、模型或企业凭证。以下在Skill目录执行。

```bash
python3 scripts/product_os.py catalog --id growth-diagnose
python3 scripts/product_os.py validate examples/synthetic.json
python3 scripts/product_os.py route examples/synthetic.json
python3 scripts/product_os.py gate examples/synthetic.json matrix
python3 scripts/product_os.py gate examples/synthetic.json document
python3 scripts/product_os.py gate examples/synthetic.json experiment
python3 scripts/product_os.py retest examples/synthetic.json
python3 -m unittest discover -s tests -v
```

复制合成样例到仓库外作为私有项目起点，并替换所有合成信息。`validate`检查来源与事实分层；`gate`还支持coordination/delivery/test/retest，缺输入返回退出码2。工具不联网、不执行SQL、不代替人审。样例里的部署回执只是测试输入，不能作为真实运行记录。

格式以examples/synthetic.json为可运行示例。sources有id/reference；facts有claim/source_ids/status/observed_at/event_date。status可为planned/reported/verified/unresolved，verified必须给verification_ref。观察日期是收到证据的日期，不能替代未知事件日期。

metric包含name/unit/population/numerator/denominator/dedup_key/join_grain/window_days/timezone/event_version/filters/proxy。baseline与retest各含metric、period_start、source_ref及实际分子分母。`retest`拒绝任何契约变化，仅返回描述性百分点变化，不计算显著性或因果。

`route`使用decision中的三个布尔条件、decided_by、reason。外部依赖优先走BRD；SELF与系统改造冲突则拒绝。

`record STATE.json EVENT.json --out NEW.json`追加不可变事件，重复相同id/内容幂等；同id不同内容拒绝，修正用新id并写supersedes。事件含id、artifact_ref、observed_at、status（planned/reported/verified/failed/blocked），verified需verification_ref。输出只创建新文件，不覆盖旧版本。将新版本设为当前状态由调用方完成。

`calibrate INPUT.json`需要validated=true、experiment_ref、analysis_ref、causal_design_reviewed=true、money_unit、expected_increment、observed_increment、total_cost，以及baseline/retest。增量为相同货币单位的贡献收益；成本含研发/运营/模型等约定成本。工具核验结构、同口径及非代理限制；实验设计和分析质量仍由审阅者负责，不从字段布尔值证明因果。

`asset-review INPUT.json`要求task/original_judgment/ai_help/human_changes/user_of_result/observed_change；同质量equal_quality=true，及manual_baseline_minutes/preparation_minutes/execution_minutes/verification_minutes/rework_minutes/maintenance_minutes/model_cost齐全才计算净节时。未测填null。另列reuse_evidence/business_effect/career_benefit，未知保持待验证。
