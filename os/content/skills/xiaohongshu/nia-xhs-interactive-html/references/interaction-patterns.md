# Interaction and module patterns

## Reusable mechanics and selection

Use these controls when the content needs them; do not add every control to every page. Describe each meaningful interaction as **reader action → visible result → available way back**. Navigation alone does not count as a content explanation.

| Need | Behavior |
| --- | --- |
| Read a paged episode | Previous/next, current chapter, keyboard and swipe; first/last states disabled. Mobile may reflow and scroll within the page. |
| Inspect evidence | Click the image to see its complete original-color version and caption. Escape/close returns focus to the same image. |
| Compare outputs | Before/after changes actual panels or images from the same task. It preserves the selected state when returning to the page and leaves both states accessible by labelled buttons. |
| Read a source | Open a compact source layer with real links, provenance and what the image supports; close returns to the reading position. |
| Reuse a prompt/file | Copy the exact associated content and expose a truthful failure state. Downloads use real existing files or embedded bytes, with a useful filename. |

For plain offline HTML, optional assets provide a tested starting implementation:

- [interaction-runtime.js](../assets/interaction-runtime.js): navigation, compare panels, image/source dialogs and copy states. No topic or palette is built into it.
- [interaction-base.css](../assets/interaction-base.css): hidden states, focus, dialog containment and reduced motion; no layout template.
- [color-tokens.css](../assets/color-tokens.css): neutral surfaces, distinct content/status colors, and a separate optional brand accent.

Keep an existing application's equivalent components when they work. Include the runtime once, after the markup or with `defer`. The file has no network or framework dependency. Inline it and local image/file bytes when delivering a single portable HTML.

Markup contract (place controls inside the `data-nia-deck` root):

```html
<body data-nia-deck data-nia-url>
  <section data-nia-page id="cover"><h1>用户确认的标题</h1></section>
  <section data-nia-page id="evidence" hidden><h2>用户材料中的证据</h2></section>
  <nav aria-label="页面">
    <button data-nia-go="cover">封面</button>
    <button data-nia-prev>上一页</button>
    <span data-nia-count aria-live="polite"></span>
    <button data-nia-next>下一页</button>
  </nav>
</body>
```

Optional bindings:

- Comparison: `[data-nia-compare]` contains buttons `data-nia-show="before|after"` and matching `data-nia-panel` elements. Use descriptive `aria-label`/button text; the runtime sets `aria-pressed`.
- Zoom: a button `data-nia-zoom` wraps the real `<img>`, or its value supplies the original-image path. Provide one `<dialog data-nia-viewer>` with an `<img>`, a caption `[data-nia-image-caption]` and a `data-nia-close` button. `data-nia-caption` may supply the source caption.
- Source dialog: `data-nia-open="source-id"` targets a native `<dialog id="source-id">`. Use `data-nia-close` for its close button.
- Copy: `data-nia-copy="content-id"` targets exact text or a textarea value. Add `[data-nia-status][role="status"][aria-live="polite"]` for success/error feedback.
- Download: use a native `<a href="actual-file" download="useful-name">`; embed the file for a portable HTML. Verify the downloaded bytes.

Unique page IDs are required. `data-nia-url` enables direct hash links; omit it when an existing router owns the URL. Keyboard navigation yields to text inputs, comparison controls and open dialogs. Do not bind a second global handler over it.

These mechanics are production infrastructure. Their test fixture is not the public article or a user-approved topic.

## Cover: choose a content verb

The cover is a small act that previews the topic. Choose the verb from the content, then design the visual around it.

| Content shape | Good cover verbs | Examples |
| --- | --- | --- |
| evolution, history, before/after | scrub, peel, slide, unfold | drag through eras; peel an old interface layer away |
| systems, relationships, ecosystems | connect, route, trace | join nodes to reveal the system |
| workflow, process, transformation | assemble, reorder, pass through | move one object through stages |
| comparison, choice, trade-off | switch, balance, branch | tilt a balance or choose a path |
| analysis, hidden mechanism | focus, magnify, reveal | move a lens to expose a layer |
| building blocks, architecture | stack, fit, compose | assemble pieces into the final model |

Requirements:

- The gesture must work by pointer, touch, and keyboard or have an equivalent accessible control.
- The first successful action should reveal the title or open the content.
- Provide an affordance without lengthy instructions.
- Keep the action short; it is an opening, not a mini-game.
- Avoid unrelated flowers, glowing spheres, particles, mascots, confetti, and decorative parallax.

## Deck navigation

- One screen occupies one viewport.
- Support visible next/previous controls, arrow keys, Space/Enter where appropriate, touch swipe, and direct page indicators when useful.
- Keep focus management predictable after a page change.
- Do not hijack normal scrolling when the layout is not truly page-based.
- Respect `prefers-reduced-motion`.
- Animate only transform and opacity.
- Use no more than three motion primitives in one episode.

Useful primitives include:

- reveal along a meaningful axis;
- shared-object transform between states;
- spotlight or mask movement;
- line drawing for a real relationship;
- opacity crossfade for reduced-motion fallback.

Do not apply the same fade-up to every element.

## Text modules

Choose two or three variants across an episode:

- editorial thesis with a large sentence and one annotated phrase;
- split argument with cause on one side and consequence on the other;
- progressive explanation revealed in two or three meaningful steps;
- pull quote paired with a compact evidence note;
- layered definition where the reader reveals depth.

## Code modules

Show real code without fake editor chrome.

- bare code field with typographic hierarchy;
- diff view focused on the changed lines;
- step-highlighted snippet controlled by the reader;
- code-to-result relationship with a simple divider or arrow.

Use syntax colors with readable contrast against the chosen neutral or topic-specific surface. Never add traffic-light dots, a fake filename bar, or terminal decoration.

## Table and data modules

- comparison matrix with one highlighted decision axis;
- before/after table with a movable divider;
- compact scorecard using verified values only;
- row-focus table where selecting a row explains its meaning.

Do not convert every table into cards. On mobile, recompose the relationship rather than allowing accidental horizontal overflow.

## Image modules

- edge-to-edge crop with one annotation layer;
- two-image juxtaposition with a meaningful reveal;
- editorial collage with clear reading order;
- real screenshot in a plain `<figure>` with a caption;
- generated conceptual image only when the content benefits and it is clearly illustrative.

Never redraw product chrome around an image. Do not use an invented product screenshot as evidence.

## Link and source modules

- inline linked source title after the supported claim;
- source ribbon containing a small number of primary references;
- endnote layer revealed on demand;
- “read next” link with an actual reason to click.

Links must remain visibly identifiable, keyboard accessible, and valid.

## Stable variation

Select modules using the topic's structure and an episode seed, not runtime randomness. Reloading the same episode should preserve its composition. The next episode should rotate at least the macrostructure, cover verb, or dominant module.
