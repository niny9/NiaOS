# Design reference DNA

Use this reference for visual builds and redesigns. It translates a set of public design directories into reusable rules for NIA episodes. Extract structure and presentation logic; never copy pixels, photography, logos, exact tokens, or a source's distinctive brand identity.

Observed from the live public pages on 2026-07-27. Recheck a source when the current page matters because these directories change.

## Brand boundary

NIA identity uses readable Chinese typography, an editorial research × digital product × builder notebook sensibility, clear writing and original-color evidence. Apply the current palette rules in `brand-system.md`: neutral surfaces, purposeful content colors, optional small pink/berry signatures. A reference's useful non-pink colors may remain.

Reference sites provide structure or one treatment axis. User-selected, licensed templates may be reused with required attribution; inspiration alone is not permission to reuse unrelated proprietary assets.

## Source-to-rule map

| Public reference | Extracted rule | Use for NIA | Do not carry over |
| --- | --- | --- | --- |
| [posts.design](https://posts.design/) | Persistent compact index beside an irregular, image-led feed; the source post and capture metadata stay attached to each reference. | Social-post examples, news/product evidence, mixed-format image walls. | Its neutral-grey shell or masonry as a default knowledge layout. |
| [Noiced](https://noiced.com/) | A very small typographic masthead and tag index frame a strict screenshot grid. The archive interface stays quieter than the work. | A “field notes” or reference-atlas screen with 6–9 comparable website captures. | Black terminal styling, tiny type, or a gallery with no explanatory thesis. |
| [Minimum](https://mnmm.xyz/) | Minimal intro copy and a low-chrome directory let a small number of large website captures carry the page. | Sparse index, paired examples, or a restrained “less UI, more work” screen. | Dark mode, excessive emptiness, or tiny website thumbnails on mobile. |
| [OGPedia](https://ogpedia.xyz/) | A concise centered manifesto opens into a consistent landscape image grid with source domains directly below. | Cover-image comparisons, OG-image anatomy, and evidence grids with clear provenance. | Copying its black surface, serif identity, or a fixed three-column grid on every viewport. |
| [Deck.Gallery](https://deck.gallery/) | The collection page previews many deck covers; each deck page turns slides into a visible storyboard with metadata in a quiet side column. | Sequence overview, chapter map, or zoomable “whole story at a glance” mode. | Treating every episode as a slide deck or importing marketplace templates. |
| [Logosystem](https://logosystem.co/) | Search and taxonomy make a large visual archive usable; each logo stays on its original presentation canvas and links to its maker. | Comparison systems, icon/mark taxonomies, filters only when the collection is genuinely large. | A logo wall without a comparison question; copying or recolouring third-party marks. |
| [Visual Journal](https://visualjournal.it/) | Near-zero interface chrome and two large project images per row create an editorial portfolio rhythm. Photography and graphic design remain untouched. | Full-bleed case-study moments, image-led evidence, and a quiet pause between dense screens. | Filling every screen with two equal images or omitting source context. |
| [BrandGuidelines.net](https://www.brandguidelines.net/) | A generous statement introduces a two-column archive of real brand-guideline covers, with source format and authorship metadata. | Brand-system comparisons, document-cover evidence, and “rule → application” examples. | Its generic centered newsletter hero or third-party brand assets as decoration. |
| [Recent](https://recent.design/) | Persistent left navigation, currentness metadata, category filters, and a dense variable-height feed support fast discovery. | Research atlas, multi-format evidence library, or optional “browse by type” mode. | Turning a linear explanation into an endless feed or copying sponsored-feed patterns. |

## The synthesis rules

### 1. Let evidence lead

When the claim depends on a real product, paper, news item, brand, or interface, use its real image:

- prefer a source screenshot, document page, product image, chart, or official diagram;
- preserve authentic colour and useful surrounding context;
- place the source title, publisher or maker, date/version, and link next to the image;
- annotate what the reader should notice rather than merely saying “source”.

Do not substitute decorative illustrations for available evidence.

### 2. Choose one structural backbone

Pick one family per episode:

- **curated feed** — posts.design or Recent; use for many heterogeneous references;
- **strict atlas** — Noiced or OGPedia; use for comparable screenshots with consistent ratios;
- **minimal directory** — Minimum; use for a small, restrained collection;
- **sequence storyboard** — Deck.Gallery; use when order and narrative progression matter;
- **taxonomy library** — Logosystem or BrandGuidelines.net; use when filtering and comparison matter;
- **editorial case study** — Visual Journal; use when one or two images deserve near-full attention.

At most one secondary source may influence a treatment axis such as captions, filters, or image crop. Never blend all families into one “template soup”.

### 3. Match the canvas to the comparison

- Use a fixed ratio when readers need to compare like with like.
- Keep original proportions when the image itself is the story.
- Use a storyboard overview when the reader needs to understand sequence.
- Use one dominant full-width image when a single example is decisive.
- Recompose grids on mobile; never shrink a desktop gallery until captions become unreadable.

### 4. Keep interface quieter than content

Navigation, filters, page indicators, and source controls should use quiet neutral surfaces and the selected content accent. A control earns space only when it changes how the reader understands or finds content.

- Hide advanced filters until needed.
- Prefer a small persistent index to repeated section pills.
- Use dates and counts as provenance, not decorative badges.
- Avoid a large generic hero before an already-strong body of work.

### 5. Design density as rhythm

Alternate:

- a sparse thesis or cover;
- a dense evidence or atlas screen;
- a quiet full-bleed example;
- a synthesis screen.

Do not repeat the same grid density across the whole episode. Premium rhythm comes from contrast.

### 6. Make the cover an authored opening

Use the current topic as the visual object. Possible structures:

- a set of source images that snap into a thesis;
- a document stack that fans into chronological order;
- a lens that reveals a real screenshot layer;
- a directory index whose selected row opens the story;
- a deck-cover orbit that settles into the first evidence page.

The action must be short, accessible, and meaningful. Do not create a generic animation gallery.

## Module routing

| Content need | Primary pattern | Optional secondary axis |
| --- | --- | --- |
| News, launches, or social evidence | curated feed | OGPedia-style source captions |
| Website or interface comparisons | strict atlas | Minimum-style quiet index |
| Brand systems or visual taxonomies | taxonomy library | Deck-style sequence overview |
| Long research with chapters | minimal directory or sequence storyboard | Visual Journal full-bleed pause |
| One decisive visual example | editorial case study | Posts-style capture metadata |
| Mixed images, tables, code, and links | linear editorial story | Recent-style type filters only in an optional browse layer |

## Anti-patterns

- Equal rounded cards for unrelated content types.
- Masonry used for prose, steps, or causal arguments.
- A gallery with no question, thesis, or annotation.
- Decorative screenshots with missing source, date, or link.
- Color overlays that corrupt the evidence.
- Fake browser or phone chrome around real screenshots.
- A cover that showcases motion but says nothing about the topic.
- Copying a site's exact colour system, logo, photography, typeface pairing, or signature layout.
- Search, tags, filters, or “online now” indicators that do not serve a real collection.

## Build declaration

Before implementation, state:

1. the selected backbone family;
2. why it matches the content;
3. the one optional supporting axis, if any;
4. which neutral surfaces and content colors support the material, and whether a small brand accent is useful;
5. which real evidence assets will appear and where their provenance is shown.
