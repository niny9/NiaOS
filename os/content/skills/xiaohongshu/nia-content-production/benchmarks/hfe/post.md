# AI 会做，为什么还会做错？

HFE 让我想追问三件事：同题多做几次是否稳定，换个表述是否稳定，最后评分看见了什么。

本篇从霓虹灯原题拆起，用可操作的构造例解释 4 提示 × 6 回答怎样估计“16 个答案全对”，再区分 97.8% 与 92.4% 的统计对象、73% 错因的分母，以及模型回答与 Agent 终态。

构造演示与订票场景均为解释例，非本人实测。读论文得来的工程验证方案仍待实际比较，不给重试或换模型编提升率。

原始材料：[HFE 官方论文](https://storage.googleapis.com/deepmind-media/papers/hfe_tech_paper.pdf)、[τ-bench](https://arxiv.org/abs/2406.12045)、[Anthropic Agent Evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)。真实摄影署名及许可见 web-image-registry.json 和页面图注。

状态：完整讲稿与视觉审稿稿；尚未真人试读、确认或制作正式成片。
