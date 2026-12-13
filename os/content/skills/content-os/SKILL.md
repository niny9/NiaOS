---
name: content-os
description: 跨账号渠道统一分流 Nia 的内容研究、选题、文案、商单、封面与 HTML、视频、播客及微信制作，按当前产物接续并使用 Fable 5.2。
---

# Content OS

先确定账号、渠道、交付形态及已有阶段。读 [生产路线](../../workflows/skill-integration.md)，用 `python3 <Content OS>/scripts/skill_registry.py --workflow <路线>` 找到实际 Skill。入库项以登记路径读取；外部能力在当前安装目录或插件目录读取。小红书账号内三个栏目转 `nia-content-production`，商单接 `nia-xhs-brand-collab`，独立视频、播客和微信按各自入口。

每次内容生产把用户已授权的任务上下文与适用规范交给 `claude-fable-5-2`，用 `scripts/run_fable.py --input … --output … --receipt …` 或具有同等型号校验的现有入口。Codex 负责取材、工具调用、事实复核、渲染、试听和质量检查，结果按实际工具运行记录。跨渠道时重新选择指标和发布物。需要外发、发布、品牌联系或上传原件时遵循该次任务已有授权。

研究或策划先保留原文、论点、条件与反证，完成解释稿后进入画面。复用已有真实制作记录，保留作者的判断和决策权。模型回执、素材、账号凭证与发布反馈按实际用途保存。

## 工作台接续

小红书按本地输入分流可用 `python3 skills/xiaohongshu/nia-content-production/scripts/control.py route --material "实操复盘.html"`，明确的栏目和阶段优先。此命令仅识别任务，不能证明已研究或已发布。NeoOS 2.0 使用 accounts/nia-ai/ip/README.md，neoos-draft.svg 与 neoos.css 只用于待核对的研究稿预览，历史样例保留原始形象。

自有 Skill 更新默认在 niny9/NiaOS 的 os/content 对应路径完成，按本目录树 AGENTS.md 测试并复核可公开内容，提交后用 scripts/sync_verified.py 核验远端 main。
跨渠道输入由 `python3 scripts/skill_registry.py --material "材料名称或简述"` 分流。命令在 os/content 下运行，仅输出已有入口和后续步骤。
