---
name: nia-xhs-interactive-html
description: "NIA Content OS 的 HTML 内容制作环节。在 NIA／AI自媒体语境下，用户说生成 HTML、把这篇做成网页、按这个出一版、修改交互或视觉时自动使用，无需点名 Skill。承接已确定的选题、文案与真实证据，完成模板适配、排版、交互和浏览器验收，再交回整体内容流程。也支持维护该环节的默认设置。"
---

# NIA Content OS · HTML 内容制作

Turn the user's material into a polished, online, one-screen-per-page interactive story. Preserve NIA identity through Chinese typography, clear writing and deliberate composition; choose a content-appropriate palette while varying structure, cover metaphor, typography rhythm, and content modules so each episode feels authored rather than templated.

## Publication medium precedence — 2026-12-02

User’s current instruction: decide the audience, series, medium, promise and evidence before producing HTML. Follow the main entrypoint’s html_presentation, not a universal desktop canvas. Image posts: 1080×1440; video inserts: 1080×1920; archive/research: 1440×900 only on explicit request. Covers automatically use the installed nia-xhs-cover skill. See [publication media](references/publication-media.md). Existing finished HTML continues at its present stage.

## Content-led page architecture — 2026-12-02

For new information posts or deep structural revisions, consume the main entrypoint’s page_logic policy at ../nia-content-production/references/page-logic.md. Fix the topic-specific reading progression before styling. Use one concrete task to connect evidence, comparison, choice and delivery. Select evidence maps, handoff flows, conditional suggestions, contrast or usable task sheets by the job of each page; do not repeat title-plus-bullets or force six pages. Preserve confirmed content and fill the internal page contract yourself rather than asking the user to re-enter it.

## Role and automatic invocation

This is the HTML production stage inside NIA Content OS. Its normal job is to create or revise the requested HTML; configuring its defaults is a maintenance operation, not the default deliverable.

- In a NIA / AI自媒体 content task, automatically load this Skill when the user requests an HTML, interactive page or revision, including “生成 HTML”, “把这篇做成网页” and “按这个出一版” when the context refers to an HTML. The user does not need to remember its name, run a command or approve its invocation.
- Enter from the current task stage. Recover confirmed topic, audience, thesis, copy, original images/sources, evidence status and delivery scope from the conversation/project. Reuse existing upstream decisions; do not restart topic selection or require the user to fill in a new form.
- Read the topic Gate once for content alignment if needed. If the Gate already handed over its result, consume that result; the two Skills must not keep handing the same task back to each other.
- Deliver actual previewable HTML, required assets, source information and browser QA. Return page IDs/order, artifact paths and any evidence gaps to the ongoing content task. Prepare page-aligned narration, screenshots/recording or video handoff only when requested by that task.
- An HTML request is fulfilled by the HTML artifact, not by a Skill explanation, settings page or template demo. A settings-only request updates the Skill without inventing an article.

Typical chain (enter at the stage already reached): **confirmed topic/material → research and evidence → copy/structure → this HTML Skill → requested narration/video/publishing assets and review**. Producing the HTML does not by itself publish content.

## Internal systems and public content are separate

User rule (2026-10-09): NiaOS is the user's private, self-use system. It is not a public-facing product, account identity, or example for Xiaohongshu content.

- Never include NiaOS, NIA Content OS, or the user's internal system names in this workflow's public HTML, titles, cover, navigation, captions, scripts, post copy, metadata, or downloadable publishing materials.
- Internal workflows may guide production in the background; do not turn them into the subject, a product proposal, an architecture recommendation, or a claimed public case. Avoid inserts such as “如果做 NiaOS” or “放进 NIA Content OS”.
- Explain the topic using public product evidence and generic, clearly labelled task examples. Account positioning and visual style do not authorize exposing private systems.
- Before handoff, scan all publishable files, including hidden page text, navigation labels and metadata, for internal names. Keep internal production notes separate from publishing assets.

## Route the request before drafting

- **Configure Skill**: “设定交互 Skill / 改默认配色 / 找模板作为基础” updates this skill and reusable assets. Deliver the installed changes and relevant checks. Do not generate an episode, voice script or topic score as a substitute.
- **Visual acceptance sample**: use the supplied copy to inspect a template. Keep it labelled as a sample; approving a template or saying “按这个来” approves the treatment, not an invented article subject.
- **Content build / redesign**: use the user's confirmed topic and material. Record the topic's source in internal notes. A temporary fixture, assistant-suggested demo or rejected article is not a confirmed topic. If no valid topic/material can be recovered, finish independent settings work and ask one concise question before drafting content.

These modes may be combined when the user actually requests both. A comparison of styles can be a public topic when the user explicitly chooses it; it is not the automatic output of improving this skill.

## NIA account content alignment

For actual Nia publication content (not Skill configuration), load the installed `nia-xhs-topic-gate/SKILL.md` when available. Apply its account positioning, content contract, practical evidence, and cross-format checks. For material-led or partial requests, reuse the existing Gate or keep the content check concise; do not add a topic pool or force a scoring dialogue. Keep this skill's visual, interaction, and browser QA rules. If the Gate skill is unavailable, state that and use the verified user brief; do not claim that it ran.

## Start from a design baseline, then adapt NIA

User correction (2026-11-10): first find a mature design baseline and concrete style references; build the structure and clear wording; then adapt the user's identity. A weak page does not become NIA by adding pink, a serif face, and a few voice rules.

For a build or redesign, read [references/baseline-first-design.md](references/baseline-first-design.md). It records the reviewed upstream sources, their roles, and the decisions they must change. Read the bundled `frontend-design` source as the primary design baseline; load a style or writing reference only for the current need. These are reviewed reference snapshots, not installed third-party runtimes.

Hallmark remains the separate local anti-slop and technical review dependency. Announce its use, read its SKILL.md and relevant references, and apply accessible controls, tokens, responsiveness, and rendered QA. Do not let its catalog or the NIA palette substitute for choosing a content-specific composition. Do not copy Hallmark into this skill.

For an explicit baseline/brand comparison, preserve a usable base treatment and a NIA treatment of the same content so the user can inspect what changed. This is a design comparison, not a model benchmark or a proven engagement uplift. Ordinary episodes need only the selected final treatment. Template source inspection and design review remain production work unless the user chooses them as the article topic.

## Choose the operation

- **Build**: the user supplies a topic or source material and wants a new interactive HTML episode.
- **Redesign**: the user dislikes an existing page or calls it generic, boring, AI-like, overly monochromatic, or not interesting enough. Preserve the content intent and implementation boundaries; replace the visual and interaction layer needed to solve the critique.
- **Audit**: the user asks what is wrong. Diagnose and rank issues without editing unless they also ask for changes.
- **Partial delivery**: if the user asks only for structure, cover concepts, voice script, title, or copy, produce only that stage.

Do not insert a scoring funnel, topic pool, trend filter, or topic-selection process into a material-led request. The normal entry point is the material the user actually provided.

## Required references

Read references progressively:

- For content builds or redesigns, read [references/content-workflow.md](references/content-workflow.md). For Skill configuration, read only the references affected by the change.
- For any visual build or redesign, read [references/brand-system.md](references/brand-system.md), [references/design-reference-dna.md](references/design-reference-dna.md), and [references/interaction-patterns.md](references/interaction-patterns.md).
- For any voice script, Xiaohongshu title, or post copy, read [references/xiaohongshu-retention-writing.md](references/xiaohongshu-retention-writing.md).
- Before handoff, read [references/quality-gates.md](references/quality-gates.md).

## End-to-end workflow

### 1. Inspect before asking

Read the source material and the existing project, if any. Identify:

- the user's actual thesis and audience;
- useful evidence, examples, contrasts, timelines, tables, images, code, and links;
- meta-prompts, duplicated conclusions, chapter-writing instructions, generic AI filler, and unrelated tail material to remove;
- existing routes, components, tokens, typography, motion libraries, and hosting configuration to preserve.

Ask only when a missing choice would materially change the result. Otherwise make a reasonable, reversible assumption and continue.

### 2. Clean and ground the content

Follow the content modes and evidence rules in `content-workflow.md`.

- Preserve the source's strongest ideas; do not summarize everything evenly.
- Remove meta-instructions and generated filler that are not part of the topic.
- Verify unstable or high-stakes claims with current primary sources.
- Never invent metrics, quotes, product capabilities, screenshots, or testimonials.
- Keep source links near the claims they support or in a compact source layer.

### 3. Build the narrative architecture

Write one sentence that states what the episode is really saying. Then choose the number and order of screens required by the material; never force a fixed 7-, 8-, or 9-page template.

Each screen must have:

- one job;
- one dominant sentence or question;
- one visual hierarchy;
- only the supporting detail that can be absorbed in one view.

Split a screen rather than shrinking text or introducing hidden vertical overflow. Use a sequence only when the content is truly sequential. Do not add numbered eyebrows to every page.

### 4. Declare a design hypothesis

Name the selected baseline and the concrete layout/reference used before naming the NIA palette. A reference must change reading order, proportions, type hierarchy, evidence placement, or interaction; merely listing its name is not use. Use the current content for a working sample, inspect the render, then apply personal tokens and voice. Do not replace the user’s already authorized choices with a new approval funnel.

Before implementation, choose and briefly state:

- the Hallmark macrostructure or structural family;
- one primary reference-DNA family from `design-reference-dna.md` and, only when useful, one supporting axis;
- the content-specific cover metaphor;
- the content module mix;
- no more than three meaningful motion primitives;
- how this episode differs structurally from the previous one while retaining the NIA brand constants.

The user should be able to redirect the concept before extensive implementation.
Do not blend all reference sites into one page. One episode gets one structural backbone; other references may influence only a named axis such as image treatment, filtering, or sequence overview.

### 5. Build the HTML

HTML is the primary artifact; do not create PPT unless the user explicitly reverses this rule.

For Xiaohongshu content, consume the main entrypoint’s html_presentation: image posts use 1080×1440, video inserts use 1080×1920. A 1440×900 desktop research/archive canvas is used only when explicitly requested. Validate fixed publication canvas exports and responsive browser previews separately. Do not turn every series into a horizontal deck.

The result must:

- work online in a real browser;
- use one viewport-sized screen per page;
- make pointer and keyboard interaction first-class on desktop while retaining touch and swipe fallbacks;
- give the cover a meaningful action that opens or explains the topic;
- use semantic HTML and accessible controls;
- use locked design tokens;
- support reduced motion and visible focus;
- use the desktop-first type scale and minimum readable sizes in `brand-system.md`;
- remain legible at Hallmark's required mobile widths without turning the desktop composition into a phone-card layout;
- avoid fake browser, phone, code-editor, or terminal chrome.

Use the interaction and content-module grammar in `interaction-patterns.md`. It defines optional reusable assets for navigation, zoom, before/after panels, source dialogs and copy states. Reuse or adapt the existing implementation once; do not attach duplicate keyboard or click handlers. Select variants deterministically from the topic or episode seed; do not visibly randomise on every refresh.

### 6. Verify in the browser

Run the full quality pass in `quality-gates.md` and Hallmark's current slop test. Inspect rendered screens, not only code.

At minimum verify:

- cover action and first transition;
- every navigation method;
- every screen at 1280×800, 1440×900, and 1920×1080 first, then the required mobile compatibility widths;
- no clipped text, horizontal scroll, accidental double-line controls, or unreadable contrast;
- reduced-motion behavior;
- real source links;
- no placeholder or invented content;
- visual rhythm across the whole episode, not only the cover.

Revise any Hallmark pre-emit axis below 3 and fix every open slop-test gate before handoff.

### 7. Produce companion copy

After the HTML is stable, create companion copy only when the full chain or those assets were requested:

1. a page-aligned pure-text voice script, with one block per screen and a truthful 3-second hook;
2. several natural Chinese title options, with the recommended Xiaohongshu title no more than 20 Chinese characters when feasible;
3. a concise post body, normally within 200 Chinese characters unless the user asks for long copy;
4. source notes or credits when useful.

Run the retention pass in `xiaohongshu-retention-writing.md`: the opening must state the value or tension immediately, each screen must earn attention with a concrete payoff, and the title, cover, opening, evidence, and conclusion must tell the same story. Treat “爆款” as a craft target, never as a guaranteed outcome.

Do not embed the voice script into the visual HTML unless the user asks.

### 8. Deliver and publish

Report:

- the finished HTML or deployed URL;
- what was structurally distinctive about this episode;
- the interaction used on the cover;
- verification status;
- any real limitation or item awaiting the user's material.

Publish only within the user's requested scope. When a hosting connector requires uploading user-supplied source material or long-form content to a remote repository, surface that scope before the upload and follow the connector's approval flow.

## Non-negotiable personal rules

- NIA is refined, friendly and readable, not an all-pink canvas. Use neutral reading surfaces, purposeful content colors, and optional small berry/pink accents. Blue, green, amber/orange and suitable dark sections are allowed; see `brand-system.md`. Do not recolor screenshots or every component into one hue.
- “Fixed style” means fixed brand constants, not the same layout every time.
- The cover must relate to the current topic. A generic flower, glowing orb, decorative particles, or unrelated mascot is not a concept.
- Start the cover with its meaningful title or content hook. Do not add a generic column label, category eyebrow, or explanatory kicker such as “一条……演进线” when it contributes no information.
- Knowledge screens prioritise reading and explanation. Interactions clarify meaning; they do not compete with it.
- Text must feel intentionally large. Never solve one-screen overflow by shrinking body copy, captions, controls, code, or table text below the size floors in `brand-system.md`; split or simplify the screen instead.
- Real screenshots, product images, charts, document pages, and source captions are evidence, not decoration. Preserve their original colours and aspect ratios unless a crop is explicitly explained.
- No card-in-card stacks, equal three-column feature grids, fake product consoles, gradient headline text, universal fade-up, emoji-as-icon UI, or decorative pills everywhere.
- No PPT-first workflow.
- No invented topic-selection workflow.
- No misleading hook, fake urgency, unsupported algorithm claim, fabricated story, fake authority, or title/cover that the body does not repay.

## Production preflight and acceptance record (2026-11-08)

- Resolve the historical name `nia-xhs-html` to this canonical skill. Search the current Project, Library / installed skills, and the corresponding GitHub repository before claiming it is missing. Record the actual paths and revisions read. A remembered conversation summary is not a substitute for reading the skill and its required references.
- Read the topic gate and the brand, evidence, interaction, and quality references before building. If local and repository copies differ, preserve the user's newer explicit rules and document the difference; do not silently downgrade to the older copy.
- For a redesign, locate and open the previous HTML when available. If only a chat description survives, label the audit as description-based and state that the old rendering has not been inspected. Never claim pixel-level review of an unavailable artifact.
- For explicitly requested archives keep the 1440×900 editorial research composition; platform publication follows the selected medium, with NIA typography and voice, a neutral-first content palette, readable Chinese type, original-colour evidence, and deliberately varied screen structures. Do not reduce it to a fixed page count or uniform title-plus-bullets template.
- Build an evidence manifest: claim, original URL, publication/version date, capture date, local file, crop explanation, and what the evidence does and does not establish. Capture actual browser pixels; do not manufacture UI, substitute decorative imagery, or equate official screenshots with personal testing.
- For practical topics, provide executable steps and the requested input / Prompt / record template. Mark protocol proposals, manually constructed fixtures, validator checks, model runs, and production outcomes separately. A fixture test cannot be described as a model comparison.
- Before delivery, open every page at 1280×800, 1440×900, and 1920×1080; then check 320/375/414/768 px compatibility, reflow, reduced motion, keyboard / pointer / swipe navigation, source links, downloads, and image loading. Save rendered previews and a machine-readable or human-readable QA record. Mobile may reflow vertically to preserve readable type; never shrink the desktop canvas into an unreadable phone thumbnail.
- A completion claim must name the actual artifact and completed checks. Report unavailable old files, remaining experiments, and exact GitHub status (local only / branch pushed / draft PR / merged). Do not say “synced” when only a patch file exists.


## 分析图与 IP 接续（2026-12-03）

当 Nia 要求增强页面结构、研究深度、信息密度或加入已选猫型 IP 时，先读取 `../nia-content-production/references/analysis-editorial.md`、`market-research-handoff.md` 和 `ip-usage.md`。使用其同源 renderer 中的证据关系图、可比矩阵或分工泳道；按主题阅读任务选结构，不能把三个栏目套同一正文骨架。新快报按实际论证拆页，旧帖不包装成新热点。IP 可省略；使用时 target 指当前图内的真实节点/行/泳道，A/B 不设永久主副关系。发布前仍做真实浏览器验收和编辑审查。


## 模型调用

内容判断、稿件、脚本、视觉方案和返修走 Content OS 的 `scripts/run_fable.py`，以 `claude-fable-5-2` 回执确认实际运行。渲染、转写、试听和发布交接使用对应工具，记录实际完成范围。


小红书新发布画面默认使用 Content OS 的 Nia 编辑视觉。先读 [发布画面输入](../nia-content-production/references/publication-input.md)。自定义 HTML 参考已确认的柔和样稿与该话题的画面需求，早期 HFE 文件留作历史档案。
