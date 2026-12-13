---
name: research-podcast-tts
description: Turn deep research, reports, notes, whiteboards, or source collections into a natural Chinese single-narrator podcast and TTS-ready text. Use when the user asks for a research podcast, 单人口播, AI配音稿, 纯净朗读文本, reduced “AI味”, fewer line breaks, coherent long-form narration, or platform-specific pause and discourse markers.
---

# Research Podcast TTS

Produce a source-grounded spoken essay that sounds like one person thinking a subject through, then derive clean and platform-marked TTS versions without contaminating spoken text with production notes.

## Workflow

1. Identify the central question, audience, desired duration, source standard, and target TTS platform. Infer reasonable defaults when the user has already demonstrated them.
2. If the script depends on current or factual claims, research before writing. Prefer primary papers, top field journals, authoritative institutions, official public events, and original research from relevant leading companies. Separate established facts, defensible inference, and speculation.
3. Build one continuous argument before polishing sentences. A useful arc is: concrete human experience → explanatory framework → evidence and cases → counterevidence → implications → bounded conclusion.
4. Write the spoken master as an essay, not as an outline. Make each paragraph carry one complete thought and lead naturally into the next.
5. Derive the requested delivery files. Preserve earlier versions unless the user explicitly asks to replace them.
6. Run the TTS and style checks before delivery.

## Natural spoken style

- Prefer connected paragraphs over one-sentence fragments. For Chinese long-form narration, usually use 300–700 Chinese characters per paragraph and a blank line only between paragraphs.
- Embed cases and numbers inside the reasoning. Explain why a case changes the argument; do not stack names and studies as a source list.
- Vary sentence length naturally. Use short sentences only for genuine emphasis.
- Use rhetorical questions sparingly. Avoid repeated “不是……而是……”, forced three-part parallelism, slogan-like conclusions, fake intimacy, and generic grand claims.
- Use transitions only when they clarify logic. Prefer content-bearing transitions such as “这个顺序很重要” over mechanical chapter announcements.
- Keep uncertainty explicit. Do not turn analogies such as “全球大脑” or “新生命” into established scientific conclusions.
- Read the draft aloud mentally. Rewrite any passage that sounds like a slide deck, policy memo, motivational speech, or model-generated summary.

## Spoken evidence

- Mention only source details a listener can use: journal or institution, year, sample size, result, and limitation when material.
- Move URLs, complete citations, source cards, and methodology notes to a separate research or production document. Never put links into a direct TTS file.
- Translate opaque acronyms and English names into pronounceable Chinese when accuracy permits. Expand journal acronyms such as PNAS to “美国国家科学院院刊”.
- Write years and measurements in a form the target Chinese voice reads reliably. Test or normalize ambiguous strings such as model versions and percentages.

## Output variants

Create only variants the user needs, but distinguish them clearly.

### Spoken master

May retain a title, section labels, source card, and production notes when these help the editor. Mark all non-spoken material explicitly.

### Pure TTS text

Include only words that should be heard. The first character must begin the narration and the final punctuation must end it. Remove:

- titles and section headings unless they should be spoken;
- duration, voice, music, transition, and pause instructions;
- citations, URLs, Markdown, source cards, and recording advice;
- bracketed stage directions and editorial comments.

### Platform-marked TTS text

Create this as a separate file from the pure version. When the user confirms the platform syntax demonstrated in this task:

- use `<#>` for a meaningful pause at a major turn, question, or conclusion;
- use `(语气词)` for a short spoken discourse marker such as `(其实)` or `(话说回来)`;
- target roughly one pause per 250–450 Chinese characters and fewer discourse markers than pauses;
- never use parentheses for ordinary asides when the platform interprets all parentheses as speech controls;
- do not add unsupported emotion or music tags.

Treat platform syntax as user-specific. If a different platform uses other tags, follow its documented or demonstrated syntax instead.

## Quality checks

- Confirm the argument remains coherent after headings and production notes are removed.
- Search the pure file for headings, URLs, Markdown, source cards, and stage directions; the result should be empty.
- Count paragraphs, characters, pause tags, and discourse markers. Reject dense markup that makes the voice sound performed or artificial.
- Inspect the first and last paragraphs and several transitions in full.
- Verify both pure and marked files are non-empty after every edit. Never derive a marked version from a truncated file.
- Report the created variants and link only the final user-facing files.


## 模型调用

内容判断、稿件、脚本、视觉方案和返修走 Content OS 的 `scripts/run_fable.py`，以 `claude-fable-5-2` 回执确认实际运行。渲染、转写、试听和发布交接使用对应工具，记录实际完成范围。
