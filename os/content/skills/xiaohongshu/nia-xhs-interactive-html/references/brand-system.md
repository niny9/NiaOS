# NIA brand system

## Brand idea

The page should feel controlled, precise, clean and quietly nerdy. Stable grids, ample whitespace and clear evidence carry the work; a small cool-pink detail adds restrained playfulness. Identity comes from a cool-neutral visual system, restrained cool-pink details, precise content and author judgment. Evidence keeps its original colours.

Recognisability comes from a small set of constants. Variety comes from content-specific structure.

## Constants

### Colour

User reference (2026-11-30): the user supplied 《Nia 审美》. It clarifies recognisable pink as a restrained detail within a cold-neutral system. It supersedes the earlier same-day broad pink/serif interpretation and the rejected dark HFE draft.

- Main surfaces: clean cool white #F7F7F7–#FAFAFA and cool greys #D9DCE0 / #BFC4CC. Structure and text: #111111–#222222. Accent: low-saturation grey-cool pink #E7CCD9 on buttons, highlights, annotations or fine details; pink and muted violet are alternatives, not a simultaneous large-area pair.
- Neutral sans-serif type, medium to light weights; slightly playful letterforms only in occasional marks. Stable single/double-column grids, ample whitespace, 1–2 focal elements. At most one restrained dislocated or asymmetric detail per frame. Matte surfaces, little shadow; no glossy glass or ornate patterns.
- One NIA brand for all three series: news bulletin (AI 冲浪速报), evidence-led research workpage (文科生拆 AI), actual project documentary (Build in Public). Share typography, signature and source notation; vary rhythm and evidence organisation. Explicit user media requests remain valid.
- Preserve original evidence colours. Relevant real photographs record source, author, date and license, with a clear Evidence / Context / Mood role. A paper's AI-generated test image is research material, not real-world photography. Prefer uncluttered real scenes, natural light and few people.
- Personal expression comes from precise questions, annotations and actual tradeoffs. A small N. / Nia typographic mark is valid; do not invent a portrait, handwritten autograph, first-person experience or model experiment.

Start from [assets/color-tokens.css](../assets/color-tokens.css). The neutral structure and pink detail are shared across series; semantic colours are used only when the information needs them.

Use named tokens. Check real text/surface combinations: normal text at least 4.5:1, large text and focus indicators at least 3:1. Preserve the project's valid tokens when it already has a design system.

### Typography

Use distinct title/body roles and weights in a neutral sans-serif system. One family is valid; the user’s reference does not require serif display type.

Suggested roles:

```css
:root {
  --font-display: "Helvetica Neue", "PingFang SC", "Source Han Sans SC", sans-serif;
  --font-body: "Source Han Sans SC", "PingFang SC", sans-serif;
  --font-code: "SFMono-Regular", "JetBrains Mono", monospace;

  --text-cover: clamp(3rem, 1.75rem + 6vw, 7rem);
  --text-screen: clamp(2.125rem, 1.5rem + 3vw, 4.5rem);
  --text-subhead: clamp(1.5rem, 1.2rem + 1.2vw, 2.25rem);
  --text-body: clamp(1.1875rem, 1.08rem + 0.45vw, 1.5rem);
  --text-support: clamp(1.0625rem, 1rem + 0.25vw, 1.25rem);
  --text-caption: clamp(1rem, 0.96rem + 0.18vw, 1.125rem);
  --text-control: clamp(1.0625rem, 1rem + 0.2vw, 1.25rem);
  --text-code: clamp(1rem, 0.94rem + 0.24vw, 1.125rem);
}
```

- Canvas follows the chosen publication medium: image 1080×1440, video insert 1080×1920, explicitly requested archive/research presentation 1440×900. For fixed publication canvases, the actual exported image and thumbnail need review; for reflowing reading pages at 1280px and wider, body text remains at least 22px, supporting text 19px, source text 17px.
- Cover titles should normally occupy roughly 56–88px on desktop; screen titles roughly 44–72px. Tune by copy length and available height rather than shrinking the reading layer.
- Display type: elegant, direct, upright, and capable of carrying a short Chinese statement.
- Body type: friendly and highly readable.
- Code type: only for real code, commands, data, or precise labels.
- Default to a 16px root size and keep browser text-size adjustment enabled.
- At a 320px viewport, body copy must compute to at least 19px; supporting text and controls to at least 17px; captions, sources, code, and table text to at least 16px.
- Visible essential text must never fall below 16px at any required viewport.
- Use line-height roughly 1.55–1.75 for Chinese body copy, 1.4–1.6 for supporting text, and 1.04–1.16 for short display statements.
- Keep comfortable Chinese line lengths: approximately 18–28 Han characters for body text and shorter for large display text.
- If the type scale causes overflow, remove secondary copy or split the content into another screen. Do not shrink the type.
- Tables and code may use focus, stepping, or zoom interactions to reduce density, but their default readable state must still respect the size floors.
- Do not italicise headings.
- Do not use tiny uppercase English labels as decoration on every screen.

Recommended desktop token override:

```css
@media (min-width: 60rem) {
  :root {
    --text-body: clamp(1.375rem, 1.25rem + 0.35vw, 1.625rem);
    --text-support: clamp(1.1875rem, 1.1rem + 0.25vw, 1.375rem);
    --text-caption: clamp(1.0625rem, 1rem + 0.2vw, 1.1875rem);
    --text-control: clamp(1.1875rem, 1.1rem + 0.25vw, 1.375rem);
    --text-code: clamp(1.0625rem, 1rem + 0.2vw, 1.1875rem);
  }
}
```

### Signature details

Use no more than two at once:

- an editorial annotation in the current content accent or a small berry signature;
- a paper-cut edge, fold, slit, or reveal boundary;
- a small active-state mark, with a textual or positional cue as well as color;
- a restrained tactile shadow that reads as paper depth, not floating SaaS cards.

These details are accents, not a template. Do not repeat the same paper object on every screen.

### Evidence imagery inside the visual system

Page colors frame the evidence. Evidence keeps its own colors, contrast and proportions.

- Keep real screenshots, charts, documents, product photography, and cited editorial images in their original colour.
- Place evidence on a quiet neutral surface with a hairline, restrained shadow, or clean negative space. Do not use a tint overlay.
- Use one dominant evidence image per screen when imagery is central.
- Caption the source, date, and what the reader should notice.
- Crop only to improve focus; never crop away the evidence needed to support the claim.
- Treat a screenshot as a `<figure>`, not as a decorative card or fake device mockup.

## Variable layer

At least three of these should change with the episode:

- macrostructure;
- cover gesture;
- dominant composition;
- display scale;
- image or diagram treatment;
- content module combination;
- motion primitive;
- summary form.

The result should remain recognisable without looking like a reskinned prior episode.

## Composition

- Prefer editorial asymmetry, large type, diagrams, meaningful whitespace, and one dominant relationship.
- Avoid a rounded outer card containing several smaller rounded cards.
- Avoid equal grids unless the content is genuinely equal.
- Avoid decorating every paragraph with a pill, badge, border, or icon.
- Use radii sparingly and vary them by role through tokens.
- Let some screens be quiet. A premium rhythm needs contrast between dense and sparse moments.

## Tone of copy

- Natural Chinese, not slogans assembled from buzzwords.
- Friendly and intellectually confident, never corporate.
- Short cover copy, concrete verbs, and honest claims.
- Playful moments should emerge from the idea, not from emoji or cute decoration.
