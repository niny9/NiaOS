---
name: wechat-draft
description: 从 NIA Content OS 的已确认主题、证据和稿件生成公众号文章的本地 HTML 预览，按用户要求接入 wechat-publisher 草稿。
---

# 公众号文章与草稿

沿用当前稿件、读者承诺与有来源的图片。需要改稿时读 [文章结构](../article-structure.skill.md) 和 [人文技术表达](../humanistic-tech-expression.skill.md)；视觉以这篇文章与公众号要求为准。

获取实际安装的 `wechat-publisher` Skill。上游为 [jiji262/wechat-publisher](https://github.com/jiji262/wechat-publisher)，本机已验证的上游版本为 `84754be2e2dfa1c6468c7c7ae25f93ca6f7ec9a8`。调用安装目录的排版工具，产出本地 HTML 和配图清单，打开预览检查手机宽度、段落、图片与来源。缺少上游时，可先完成 Markdown 和本地 HTML，标明草稿接口状态。

明确要求上传公众号草稿时使用实际已配置的工作账号，并通过对应 Skill 的上传入口。把返回的草稿凭据记录在本地。凭证由本机配置提供，平台发布以实际回执核实。
