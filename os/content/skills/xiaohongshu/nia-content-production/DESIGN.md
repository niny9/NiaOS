# Design Philosophy

## Controlled clarity

冷静、商务、干净、nerd、干练；稳定结构中保留少量甜酷与反规则细节。以用户提供的《Nia 审美》为主要依据。

### Reference Aesthetic

- 用户《Nia 审美》：冷静、干净、稳定控制感。
- COS：中性轮廓、规则网格与留白。
- Miu Miu：仅取少量甜酷细节。
- 川久保玲：局部解构，单屏一处，主体仍稳定。

### Three Art Directions

1. **News Bulletin**：AI 冲浪速报，简明快讯与真实官方图。
2. **Research Workpage**：文科生拆 AI，原证据、度量与机制。
3. **Builder’s Record**：Build in Public，真实项目、过程与取舍。

Not fixed templates. Adjust per topic.

### NIA visual system — authoritative reference, 2026-11-30

用户后续提供《Nia 审美》。这份明确参考覆盖本轮早期“大面积粉白 + 衬线”的解释，也覆盖迁移稿深黑默认。

- 冷白 #F7F7F7–#FAFAFA 与冷灰 #D9DCE0 / #BFC4CC：主要表面。
- 黑 / 深灰 #111111–#222222：文字、轮廓和稳定结构。
- 冷粉 #E7CCD9：按钮、高亮、局部批注、细节线；同屏选粉或灰冷紫其一。粉色识别来自稳定重复的细节，不铺满整张画面。
- 原证据、摄影与数据保持原色，使用角色与来源清楚。
- 中文及英文以中性无衬线为主，字重中等偏细。少数字标可稍俏皮。
- 单列 / 双列规则网格、充分留白，1–2 个主角；每屏最多一处轻微错位、斜切或单侧粗线。避免将风格变成通篇不对称杂志排版。
- 哑光、干净，少阴影、无玻璃高光与复杂花纹。人物与场景优先整洁、少人和自然光。

三个栏目共用颜色、字标、字体、图注和来源格式；变化在节奏、镜头、信息和证据组织。配置见 [references/series-profiles.json](references/series-profiles.json)。

### Personal expression

小型 N. / Nia 排版字标、具体的作者批注、问题与取舍组成个性。批注说明读者应注意哪个分母、细节或证据缺口。没有本人照片就保留排版字标；没有实测就写研究解读或待测方案，不补造经历、手写签名或肖像。

### Type Candidates

- PingFang SC / Source Han Sans：标题与正文
- Helvetica Neue / Arial：拉丁文字
- SF Mono / IBM Plex Mono：仅用于数据、代码或采样标签
- 少数字标可使用稍俏皮字体，避免装饰性手写批注

Use actual available fonts.

### Prohibited Design

- Generic SaaS dashboard
- Purple-blue gradient tech
- Full-screen rounded cards
- Glassmorphism stacking
- Meaningless icons
- Fake product UI
- Sticker-style image collage
- Overuse of large text blocks
- Low-quality AI illustration

## Image Strategy

Three types with explicit function:

1. **Evidence**: Proof of claims (original paper figures, official screenshots, actual experiment results)
2. **Context**: Real-world understanding (product, tech, scenario)
3. **Mood**: Atmosphere and aesthetics (real photography only)

No AI-generated images as evidence substitutes. Distinguish generated creative elements from real proof.

### Acquisition Requirements

- Record URL, author, date, license
- Verify accessibility
- Download locally
- Validate decode
- Preserve context
- Ensure clarity
- No meaning-altering crops
- Support offline HTML load
- Block publication on missing core evidence

## HTML Standards (When Requested)

- Canvas: 1440×900 horizontal
- Keyboard navigation, edge click, recording mode
- 12-column grid reference
- 88px horizontal margins
- Typography: 48-72px title, 28-36px body
- Each page: one core question/judgment, one main visual focus

No meaningless save buttons, unavailable interactions, or empty workflow descriptions.

### Multi-Engine Strategy

One primary design engine per piece. Candidates:
- huashu-design: Complex depth topics
- frontend-slides: High-quality web presentation
- guizang-ppt-skill: Editorial magazine style
- Taste Skill: Independent aesthetic review

新设计需要方向比较时实际生成候选并渲染；已选方向的明确返修直接迭代。2026-11-30 用户提供《Nia 审美》后，保留大幅真实证据，按冷白灰黑、中性无衬线、局部冷粉重新排版；明确参考优先于先前候选风格。

### Browser Validation

Check actual browser at 1440×900, 1280×800:
- Page overflow, image/font load
- Chart accuracy, navigation, recording mode
- Animation timing, visual focus
- Save per-page screenshots

No design reference images as HTML render proof.

## Three Series, Different Production

1. **AI 冲浪速报** (30-60s): Real person narration, official news images, product screenshots, dynamic subtitles. Full HTML is not the default; explicit user requests and short inserts remain allowed.

2. **文科生拆AI** (90-180s, complex 4-6min): Real person narration, original paper figures, product screenshots, experiment recordings, dynamic mechanism diagrams, editorial data viz, horizontal HTML when needed.

3. **Build in Public** (120-240s): Real footage, workspace photography, dev recordings, product demo, documentary editing, personal voiceover. Prefer actual product recording; use explanatory HTML overlays when requested or needed.

Prohibit making all series PPT-style explanations.

三个栏目共享接续、选题 Gate、来源核验、作者判断、完整脚本、素材管理、独立 QA、本人确认和反馈。`route` 按栏目输出不同制作路径，已有 HTML / 原片 / 成片从现阶段继续。配置与路由验证通过不代表三个栏目的完整视频都已制作验收。
