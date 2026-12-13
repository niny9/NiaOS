# Content OS 制作流程

先读取 [主 Skill](../skills/xiaohongshu/nia-content-production/SKILL.md)，按本次交付物进入相应阶段。不同渠道的产物可以复用同一份来源、主判断和素材清单。

| 阶段或交付物 | 入口 | 交接 |
| --- | --- | --- |
| 小红书选题 | [Topic Gate](../skills/xiaohongshu/nia-xhs-topic-gate/SKILL.md) | 读者、问题、承诺与证据状态 |
| 研究与稿件 | [研究](../skills/xiaohongshu/nia-content-production/modules/research.md)、[写作](../skills/xiaohongshu/nia-content-production/modules/editorial.md) | 来源、论点、反证、已核对的正文或逐字稿 |
| HTML 与封面 | [HTML Skill](../skills/xiaohongshu/nia-xhs-interactive-html/SKILL.md)、[封面](../skills/xiaohongshu/nia-xhs-cover/SKILL.md) | 可预览页面、截图、交互及逐页顺序 |
| 商单 | [品牌合作](../skills/xiaohongshu/nia-xhs-brand-collab/SKILL.md) | Brief、审批脚本、实测证据、录制和剪辑清单 |
| 视频与动效 | [视频编辑](../skills/video/nia-video-editing-os/SKILL.md)、[剪映接入](../skills/video/content-os-video-edit/SKILL.md)、[片头](../skills/video/spiral-text-intro/SKILL.md) | 实际时间码、素材、预览、可编辑工程及验收 |
| 播客 | [The Z Prompt](../skills/podcast/the-z-prompt-solo-workflow/SKILL.md)、[研究口播](../skills/podcast/research-podcast-tts/SKILL.md) | 完整稿、声音与来源、节目说明、成品校验 |
| 公众号 | [文章与草稿](../skills/wechat/wechat-draft/SKILL.md) | 文章、原图和本地预览，按要求保存草稿 |
| 复盘 | [反馈与学习](../skills/xiaohongshu/nia-content-production/modules/learning.md) | 同口径数据、人工时间和下一次制作建议 |

[能力目录](../skills/catalog.json) 列出随仓库交付的自有 Skill、公众号适配入口和外部依赖。各分类下的旧版 `.skill.md` 文本提示保留作历史兼容，旧命令依赖旧运行器。当前可用的剪映接口对应 [版本锁定](../jianying-headless.lock.json)，须按上游许可证使用。Market OS 的共享交接验证器位于 `os/market/content-research`。独立部署 Content OS 时可安装同一 Market Skill。私有语音和发布凭据由各工具从本机环境读取。


跨渠道能力和 Fable 5.2 运行入口见 [生产路线](skill-integration.md)。
