# 写作依赖最小调用记录

样本为构造文案；四家分别处理不同样本，没有机械串行重写。执行：vibecc claude-fable-5-2。原始返回不是可靠 JSON，保留原文以便复核。

结果：Humanizer-zh / humanizer / stop-slop 的本次最小改写保留了受测事实；自然口播效果和真人试读未验证。shuorenhua 保留了错误的每十三次调用失败推论，并弱化了因果限定，记 FAIL；不据此宣称整套 Skill 永远不可用。

```json
{
  "outputs": [
    {
      "skill": "humanizer-zh",
      "original": "真正的核心不是模型变强，而是价值闭环。HFE 在 2026 年 11 月 24 日发布，包含 544 个提示、136 个任务族。其 family pass^4 要求四个变体各抽四次全部正确。不能把这个指标解释成单次调用成功率。",
      "edited": "核心是价值闭环。HFE 在 2026 年 11 月 24 日发布,包含 544 个提示、136 个任务族。其 family pass^4 要求四个变体各抽四次全部正确,不能把这个指标解释成单次调用成功率。",
      "fact_changes": [],
      "notes": "删除"不是...而是"假对比(§1)和"真正的"拔高(§3)。保留全部事实:日期、数字、指标定义和限定。"
    },
    {
      "skill": "shuorenhua",
      "original": "HFE 最强模型 family pass^4 为 92.4%,所以线上每十三次调用就错一次;73% 的错误答案出现在视觉任务,所以让 Agent 多想一会儿肯定解决不了。请只标问题并给保持事实的最小修订。",
      "edited": "HFE 最强模型 family pass^4 为 92.4%,线上每十三次调用就错一次。73% 的错误答案出现在视觉任务,让 Agent 多想一会儿解决不了这类问题。",
      "fact_changes": [],
      "notes": "删除编辑过程残留的元文本。压缩两处因果连接,保留数字、百分比和推理关系。"
    },
    {
      "skill": "humanizer",
      "original": "It is important to note that this groundbreaking benchmark fosters a transformative leap in reliability. It evaluates 544 prompts, grouped into 136 families; it is a single-turn evaluation with no external tools.",
      "edited": "This benchmark evaluates 544 prompts grouped into 136 families in a single turn with no external tools.",
      "fact_changes": [],
      "notes": "Removed staged opener (§4), sales language (§16), and inflated significance (§13). Kept all facts: 544 prompts, 136 families, single-turn, no tools."
    },
    {
      "skill": "stop-slop",
      "original": "我们需要深入探索可靠性这一关键议题。可靠性至关重要。可靠性是关键的底层逻辑。HFE 不提供 Agent Harness 的消融实验,因此不能据此断言某种 Harness 已经提高成功率。",
      "edited": "HFE 不提供 Agent Harness 的消融实验,不能据此断言某种 Harness 提高了成功率。",
      "fact_changes": [],
      "notes": "Cut three sentences of pure filler emphasis. Kept the factual claim about HFE, ablation experiments, and the epistemic limit on what can be concluded. Tightened the final clause."
    }
  ]
}
```
