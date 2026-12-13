# Content OS 维护

自有 Skill 使用本检出的 skill-registry.json 定位唯一源码。兼容别名沿用 canonical_id，外部 Provider 和本机实例配置独立保留。修改账号、栏目、HTML 或制作路由时先核验账号范围、真实材料与使用权。NeoOS 2.0 以 accounts/nia-ai/ip/README.md 为准，试样不能替代批准原图。

完成每次 Content OS Skill 更新时，默认同步到 niny9/NiaOS 的 os/content/ 对应目录。检查远端 main 是否有并行变更，复核完整差异和敏感信息，只暂存本次可公开的源码与测试。执行 registry --check 及相关回归，提交后执行 python3 os/content/scripts/sync_verified.py。记录远端提交链接及核对结果。不得强推、上传凭据、草稿、原始素材、实例路径或日志，失败时保留本地变更并报告。
