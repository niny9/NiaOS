# 栏目 HTML 历史档案

这里保留早期 HFE 与三栏工程验证。当前出图以 [新版样稿输入](../toolchain-depth/publication-soft.json) 和 [发布画面输入](../../references/publication-input.md) 为准。

这组样稿展示同一 Nia 品牌基底如何按栏目场景改变画面结构。它们是制作案例，不是已发布的小红书内容，也不声称有真实受众或模型实验结果。

| 栏目 | 画面形式 | 交互 / 证据 |
| --- | --- | --- |
| AI 冲浪速报 | 1080×1920 竖屏单页新闻简报 | 切换 HFE 两种统计口径；同时保留发布日期、官方来源、作者判断和边界 |
| 文科生拆 AI | 1440×900 横版证据讲解 | 以仓库中的 HFE 案例为例，展示原始证据、统计口径、反例与适用边界 |
| Build in Public | 1440×900 桌面优先项目档案 | 嵌入真实 HFE 页面截图；切换“判断 / 返修 / 验收”查看制作记录 |

三栏共用事实核验、作者确认和质量门槛；信息结构与交互按使用场景设计。视觉使用冷白灰黑、无衬线和小面积灰冷粉，符合 Nia 品牌规则。

## 预览

### AI 冲浪速报

![AI 冲浪速报竖版预览](renders/surf-bulletin-1080x1920.png)

[打开单页简报](ai-surf-news.html)

### Build in Public

![Build in Public 档案预览](renders/build-record-1440x900.png)

[打开项目档案](build-in-public-record.html)

## 来源与边界

- 速报引用 Google DeepMind 的 HFE 公告和技术报告；页面明确说明没有个人模型实验。
- `assets/station-departure.jpg` 是真实车站照片，只作情境图片，不代表 HFE 测试任务。作者 JustARandomEditor123，原图发布于 2024-12-01，许可 CC BY-SA 4.0；[原图与许可](https://commons.wikimedia.org/wiki/File:Central_Station_Departure_Board.jpg)。仓库副本为适合网页加载的缩小版本，继续遵守原许可。
- `assets/hfe-page3-live.png` 是既有 HFE 页面第 3 页的实际截图，用作 Build 案例中的真实产物。
- 两份新页面在 320、375、414、768、1280、1440、1920 px 宽度下完成响应式检查；14 组视口均无横向溢出，页面图片加载，控制台无错误。交互检查覆盖指标切换，以及项目档案的返修和验收说明。明细见 [browser-qa.json](browser-qa.json)。
- 浏览器验收不等于独立艺术终审、真人试读、受众理解实验、成片验收或发布确认。
