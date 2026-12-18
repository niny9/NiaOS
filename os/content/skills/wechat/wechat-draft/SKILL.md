---
name: wechat-draft
description: 从 NIA Content OS 的已确认主题、证据和稿件生成公众号文章的本地 HTML 预览，按用户要求接入 wechat-publisher 草稿。
---

# 公众号文章与草稿

沿用当前稿件、读者承诺与有来源的图片。需要改稿时读 [文章结构](../article-structure.skill.md) 和 [人文技术表达](../humanistic-tech-expression.skill.md)；视觉以这篇文章与公众号要求为准。

## NEXIS Lab

1. 根据稿件选用热点、模型实测或 Skill 拆解。先执行 `python3 references/verify_nexis.py` 核对本地栏目、参考材料和发布器版本。选题、材料与事实核验完成后再排版。
2. 在 Content OS 中使用已安装的 `nexis-wechat-publisher`。凭据从本机私有配置读取，微信请求统一走 `NEXIS_WECHAT_PROXY_URL`。仅记录微信实测结果。出现 40164 时核对对应账号与出口，保留此前白名单。
3. 先展示手机预览、标题、摘要、来源和封面。正式稿包须通过原生预检。仅在用户明确同意保存该账号和版本后交给原执行器。新建检查重复标题，更新必须指定原草稿。禁止改写已审 HTML 或自动群发。
4. 只读成功仅表示可查草稿箱。保存成功须有微信草稿凭据和 `draft/get` 反查通过的回执。提交结果不明时停止重复写入。保留失败、恢复及回读记录。

其他账号可沿用原 [wechat-publisher 排版工具](https://github.com/jiji262/wechat-publisher) 生成本地预览。缺少该账号的独立授权时只交付本地文件。

## 模型调用

仅可把用户许可的公开材料名称交给 Fable 5.2。版本核对、排版、草稿交接和回读在本地执行。
