# Quality gates

For a rendered publication, run Hallmark's current pre-emit critique and slop test first. The gates below are the NIA-specific overlay and the minimum fallback if Hallmark cannot be loaded. For Skill configuration, validate changed rules/assets and exercise affected interactions; article, script and publishing gates apply only when those outputs were requested.

## Scope

- [ ] The output matches the requested operation: Skill configuration, visual acceptance sample, or publication content.
- [ ] A publication topic comes from the user's confirmed brief/material, not an internal template test, assistant fixture or rejected sample.
- [ ] Configuration-only work updates the actual Skill/assets; it does not substitute a new article or topic scoring.

## Content

- [ ] Public HTML and companion assets contain no NiaOS, NIA Content OS, or other private system names; internal production systems are not presented as public products or cases.
- [ ] The episode has one clear thesis.
- [ ] Every screen has one job and one dominant sentence or question.
- [ ] Meta-prompts, duplicated summaries, unrelated tail instructions, and generic AI filler are removed.
- [ ] No invented statistic, quote, testimonial, logo, product capability, screenshot, or source.
- [ ] Unstable claims are verified and linked.
- [ ] Page count follows the material rather than a fixed template.
- [ ] A sequence is numbered only when the content is truly ordinal.

## Xiaohongshu voice-script retention

- [ ] The first spoken sentence is a truthful, context-free 3-second hook.
- [ ] The hook is paid off within 15 seconds and the first 30 seconds match the title and cover.
- [ ] Every screen has a mini payoff and ends with a useful bridge to the next question.
- [ ] The strongest evidence is introduced early enough to earn attention.
- [ ] No more than two consecutive spoken sentences remain purely abstract.
- [ ] Numbers are attributed and non-comparable measurements are not presented as a ranking.
- [ ] The ending compresses the thesis and asks one specific, answerable question.
- [ ] There is no fake urgency, fake story, fake authority, empty clickbait, or unsupported algorithm claim.

## Brand

- [ ] Neutral surfaces and content-appropriate colors carry the page; the design has not collapsed into all-pink backgrounds, headings, panels and controls.
- [ ] It feels premium, friendly, and interesting rather than cute, neon, corporate, or black-tech.
- [ ] Display and body typography have distinct roles.
- [ ] Headings are upright and readable.
- [ ] Brand constants are present without copying the previous episode's layout.
- [ ] Each content/state color has a consistent role. Pink/berry, if used, is a small optional signature; blue, green, amber/orange and other suitable colors are not prohibited.
- [ ] Real evidence imagery retains its authentic colors; brand treatment does not recolor charts or screenshots.

## Typography size

- [ ] At 1280px and wider, computed body text is at least 22px.
- [ ] Desktop supporting text and controls are at least 19px.
- [ ] Desktop captions, sources, code, and table text are at least 17px.
- [ ] Desktop cover titles are normally 56–88px and screen titles 44–72px, adjusted only for copy length and viewport height.
- [ ] At 320px wide, computed body text is at least 19px.
- [ ] Supporting text and controls are at least 17px.
- [ ] Captions, sources, code, and table text are at least 16px.
- [ ] No essential visible text is below 16px at any required viewport.
- [ ] Chinese body line-height is comfortable and line length is approximately 18–28 Han characters.
- [ ] Cover and screen headings use the large display tokens and remain safely wrapped.
- [ ] At 200% browser zoom, the reading order remains complete and no essential text is clipped.
- [ ] Screens that cannot hold the larger type were split or simplified rather than compressed.

## Reference DNA and evidence imagery

- [ ] One reference-DNA family is the structural backbone; other references influence at most one named axis each.
- [ ] Inspiration and actual template reuse are distinguished. Licensed template reuse keeps attribution; unrelated proprietary photography, marks or site assets are not copied.
- [ ] Every factual image has a useful caption, source link, and date or version when relevant.
- [ ] Each image answers a content question; decorative filler images were removed.
- [ ] Repeated images use a consistent comparison canvas, while editorial images may keep intentionally varied proportions.
- [ ] A multi-page source or deck is shown as a sequence overview only when order matters.
- [ ] Search, filters, tags, and metadata exist only when the amount of content makes them useful.
- [ ] No inspiration-wall masonry is used for prose-heavy knowledge screens.

## Cover

- [ ] The cover action is derived from the topic.
- [ ] The gesture previews the idea and opens or reveals the content.
- [ ] Pointer, touch, and keyboard users can complete it.
- [ ] The interaction is understandable without a tutorial.
- [ ] There are no unrelated flowers, orbs, particles, mascots, or generic decorative motion.

## Anti-AI structure

- [ ] No repeated hero → equal cards → CTA rhythm.
- [ ] No outer rounded card filled with nested rounded cards.
- [ ] No equal three-column feature grid unless the information is truly equal.
- [ ] No fake browser, phone, terminal, editor, or product-console chrome.
- [ ] No gradient headline text.
- [ ] No decorative eyebrow or `01 / SECTION` label on every screen.
- [ ] No pills and badges used as universal decoration.
- [ ] No emoji standing in for interface icons.
- [ ] No universal fade-up, `transition: all`, or hover-scale treatment.
- [ ] Dense and quiet screens create a deliberate rhythm.

## Interaction and accessibility

- [ ] Click, keyboard and swipe navigation work without stealing input, comparison-widget or dialog interactions. First/last buttons, direct page navigation and browser hash behavior stay consistent.
- [ ] Focus is visible; page changes focus the new heading, and closing an image/source dialog returns focus to its opener. A transparent layout layer does not intercept image or navigation clicks.
- [ ] Reduced motion produces a complete, understandable experience.
- [ ] Motion uses transform and opacity only and communicates state or structure.
- [ ] Interactive controls have real hover, focus, active, disabled, loading, error, and success behavior where those states apply.
- [ ] Links are visibly links and open the intended source.
- [ ] Semantic headings, buttons, labels, and regions are used.

## Responsive and one-screen behavior

Verify the primary composition at 1280×800, 1440×900, and 1920×1080 first. Then verify functional compatibility at 320, 375, 414, and 768 CSS pixels.

- [ ] No horizontal scroll; `html` and `body` use `overflow-x: clip`.
- [ ] Each screen fits the three required desktop viewports without clipping essential content.
- [ ] Overloaded content is split rather than shrunk.
- [ ] Clickable labels do not wrap to two lines.
- [ ] Display headings can wrap long Chinese or Latin strings safely.
- [ ] Image-bearing grids use `minmax(0, 1fr)`.
- [ ] Mobile layouts recompose rather than forcing the desktop canvas into phone-card proportions.
- [ ] Controls stay reachable around safe areas.

## Implementation

- [ ] All colours and font families use named tokens.
- [ ] A portable `tokens.css` exists when Hallmark requires it.
- [ ] Existing production routes and global styles were preserved unless the user approved broader changes.
- [ ] Original evidence and upstream reference snapshots are preserved. Any requested Skill/source changes are intentional, scoped and recorded.
- [ ] Runtime errors, console errors, and broken assets are resolved.
- [ ] The first non-empty CSS line contains the current Hallmark stamp.
- [ ] `.hallmark/log.json` records the structural choice when Hallmark requires it.

## Handoff

- [ ] Rendered screens were visually inspected.
- [ ] The cover action and all navigation methods were tested.
- [ ] The Hallmark pre-emit scores are all at least 3.
- [ ] The Hallmark slop test has no open gates.
- [ ] Voice script, titles, and post copy were produced only at the requested scope.
- [ ] The delivery identifies the cover interaction, structural distinction, verification status, and any real limitation.
