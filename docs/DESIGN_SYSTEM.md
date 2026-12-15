# Academic Design System

Profile links use the shared `academic/profile-icon.html` inline SVG registry. Location, institution, email, GitHub, LinkedIn and YouTube have dedicated shapes; other configured academic and social links use a neutral link glyph until an approved local shape is added. The component reserves dimensions in markup and does not depend on icon fonts. The GitHub path is reused from the existing footer icon; the other simple shapes are maintained in this repository. No remote icon service or separate icon-font dependency is used. When adding a platform mark, use a locally hosted shape only after checking the platform's current brand rules/license and record the source, version/date, and attribution here; otherwise keep the generic link fallback. The development showcase includes synthetic future-link examples and is excluded from production.

This site uses the AcademicPages/Jekyll foundation with a shared token layer and small composable academic components. Preserve the existing understated teal, neutral, light/dark appearance. Prefer existing components and page variants before adding CSS, JavaScript, or a custom layout.

## Sources of truth

- `_sass/design-system/_tokens.scss` is the semantic CSS-token source for colors, fonts, type sizes, reading measures, spacing, borders, radii, shadows, controls, and animation timing. Palette files distinguish page canvas, card surface, grouped-record surface, form-control surface, muted surface, and border colors in both themes.
- `_sass/_themes.scss` owns Sass breakpoint values used by media and container queries, including the 600px mobile breakpoint, the 48rem shared panel composition threshold, the 40rem/70rem academic-grid thresholds, and the 58rem CV detail-column threshold. These thresholds are not duplicated in page styles.
- `_sass/theme/` holds the existing theme palette values. Do not put component-specific colors there.
- `_sass/design-system/_components.scss` and `_sass/design-system/_math.scss` style the reusable design-system components. Existing AcademicPages layout partials consume the same semantic tokens.
- `_data/academic_sections.yml` controls section activation, record source, presentation variant, navigation order, and homepage-card inclusion. The page front matter remains the source of its public title and permalink.
- `_academic_records/` is the shared collection for newly activated academic sections. Existing `_portfolio/`, `_talks/`, `_teaching/`, and `_data/coursework.yml` remain canonical for current records.

CSS tokens are declared in `:root`, so existing light/dark palette switching remains immediate. Use `--color-*`, `--font-*`, `--type-*`, `--space-*`, `--radius-*`, `--control-target`, and `--motion-*` in new components; do not add new hard-coded theme colors or parallel token scales. `prefers-reduced-motion` sets motion durations to zero and is also covered by the permanent browser checks.

The theme palette partials are the canonical source of light and dark surface values. Semantic aliases in `_tokens.scss` are the only color names new components should consume: `--color-canvas`, `--color-surface`, `--color-surface-muted`, `--color-surface-group`, `--color-control-surface`, `--color-border`, and `--color-border-strong`. The style guide shows these side by side in both themes. Keep cards, grouped records, controls, and neighboring entries distinguishable without relying only on shadows or saturation. Typography and responsive breakpoint primitives remain centralized in `_sass/_themes.scss` because the existing Sass and Susy mixins consume them; its collection breakpoints are also the values interpolated into container queries. Do not restate a breakpoint or type scale in page-specific SCSS.

The SITE-015 palette is a candidate visual refinement, not an approved baseline. See [`THEME_PALETTE_PROPOSAL.md`](THEME_PALETTE_PROPOSAL.md) for token values and matched before/after captures. Keep the approved reference in [`VISUAL_BASELINE.md`](VISUAL_BASELINE.md) intact until the user approves a new baseline.

## Component interfaces

| Component | Interface | Variants and behavior |
|---|---|---|
| Academic collection page | `_layouts/academic-collection.html`; front matter `section_id`, `title`, `permalink`, optional `description` | Shared page title/sidebar/container; page body selects a presentation include. |
| Academic detail page | `_layouts/academic-record.html`; collection record front matter | Long-form detail with shared metadata/resources. Set `mathematical: true` to add readable math layout. |
| Section dispatcher | `{% include academic/section.html section_id=page.section_id %}`; optional `section` and `records` overrides for test fixtures | Reads the production registry and canonical collection by default, then selects the configured presentation. Fixture overrides are used only in the development showcase. No section-specific CSS or JavaScript. |
| Card grid | `academic/presentation/card-grid.html`; `records`, optional `empty_title`, `empty_message` | Responsive one to three-column cards based on the collection container. |
| Publication list | `academic/presentation/publication-list.html`; same arguments | Ordered, compact bibliographic list with dates, metadata, and resources. |
| Chronological list | `academic/presentation/chronological.html`; same arguments | Reverse chronological timeline records; mobile remains one column. |
| Timeline | `academic/presentation/timeline.html`; same arguments | Timeline variant composed from chronological entries. |
| Structured records | `academic/presentation/structured-records.html`; same arguments | Compact record rows for coursework-like and awards data. |
| Record card | `academic/record-card.html`; `record` | Type, title, metadata, summary, tags, and resources; text clamps only in previews, while detail pages retain full content. |
| Metadata | `academic/record-meta.html`; `record` | Optional `record_type`, `context`, `venue`, `completion_term`, `date`, and `status`. |
| Tags | `academic/tags.html`; `tags`, optional accessible `label` | Wraps naturally at narrow widths. |
| Resource links | `academic/resources.html`; `resources`, `title` | `resources` is a list of `{label, url, primary}`; `url` may be a local path or absolute URL. |
| Empty state | `academic/empty-state.html`; optional `title`, `message` | Accessible status region; use when a configured section has no records. |
| PDF embed | `academic/pdf-embed.html`; `src`, accessible `title`, optional `download_label` | Responsive native iframe with an explicit download/open link. |
| Navigation links | `academic/navigation-links.html`; `current_url`, optional `item_class` | Reads active registry entries and resolves the matching page title/URL from `site.pages`. Desktop, mobile, and no-JavaScript menus share it. |
| Homepage cards | `academic/navigation-cards.html` | Uses active entries marked `home: true`; eyebrow labels live on the page as `home_eyebrow`. |
| Responsive panel pair | `.academic-panel-pair` wrapper | One column by default; at 48rem of available container width, places two panels side by side. Use for a primary/supporting pair such as homepage introduction + site navigation or CV download + section navigation. Children keep their own semantic card classes and remain top-aligned. |
| Page header with controls | `.academic-page-header.academic-page-header--controls`; children `.academic-page-header__copy` and `.academic-page-header__actions` | Single column by default. Inside an `.academic-collection` container, uses two columns at the shared 48rem content-width threshold. Put title, concise description, and optional count summary in the copy; place related filters/actions in the actions region. A page using its own heading in this composition sets `title_in_content: true` to avoid a duplicate layout heading. |
| Existing portfolio/talk/coursework/teaching cards | `portfolio-card.html` (`project`, optional `compact`, `heading_level`); `talk-card.html` (`talk`); `coursework-card.html` (`course`, `level`, `status`); `teaching-timeline-entry.html` (`experience`) | Keep these collection-specific interfaces where their metadata differs. They share the academic card, metadata, tag, resource, and focus tokens. |

### Example: add a configured section page

Copy `docs/content-templates/future-section.md` into `_pages/`, set a unique `section_id`, public `title` and `permalink`, then include the dispatcher in the page body. Add matching records from `docs/content-templates/academic-record.md` under `_academic_records/`. The section record and page use the existing components; do not create section-specific selectors or scripts.

```liquid
{% include academic/section.html section_id=page.section_id %}
```

Choose only a supported registry variant: `card-grid`, `publication-list`, `chronological`, `timeline`, `structured-records`, or `long-form`. `long-form` controls the index; each detail page retains full markdown content.

### Component usage examples

Use the page-header structure for a title and short introduction, then select a layout through the registry dispatcher:

```liquid
<header class="academic-page-header">
  <h1>{{ page.title | escape }}</h1>
  <p class="academic-page-header__description">A concise section introduction.</p>
</header>
{% include academic/section.html section_id=page.section_id %}
```

For a custom page that composes a single shared record, pass record metadata rather than creating a new card style:

```liquid
{% include academic/record-card.html record=record %}
{% include academic/resources.html resources=record.resources title=record.title %}
{% include academic/empty-state.html title="No records yet" message="New entries will appear here." %}
```

The dispatcher selects one of the documented presentation variants; do not nest variants to get extra spacing or columns. Use `.academic-math` with the semantic statement classes from [MATH_WRITING.md](MATH_WRITING.md) for long-form mathematical content.

Compose compact landing-page panels without custom layout CSS:

```liquid
<div class="academic-panel-pair">
  <section class="academic-card">Primary introduction</section>
  <nav class="academic-card" aria-label="Related links">Supporting links</nav>
</div>
```

The pair responds to the `.academic-collection` content container, so hiding the profile panel can enable the two-column composition without tying it to a viewport-only breakpoint. Do not force wide prose into the narrower supporting panel; use the primary panel for the main text.

Compose a page header with related controls using the shared header variant:

```html
<header class="academic-page-header academic-page-header--controls" aria-labelledby="section-heading">
  <div class="academic-page-header__copy">
    <h1 class="academic-page-header__title" id="section-heading">Section title</h1>
    <p class="academic-page-header__description">A concise description.</p>
    <p class="academic-collection__summary">A short data summary</p>
  </div>
  <div class="academic-page-header__actions">
    <!-- A compact filter form or related page controls. -->
  </div>
</header>
```

Keep the composition inside the `.academic-collection` query container. It stacks automatically when available width is narrow and pairs context with controls when the sidebar is hidden or the screen is wider.

## Typography and First-Paint Stability

The approved website font stack is the semi-casual AcademicPages system sans-serif stack declared in `_sass/_themes.scss`. Semantic `--font-body` and `--font-heading` tokens use Sass `inspect()` so quotes around platform and multiword font names survive CSS custom-property compilation. Keep the body line-height at the pre-PR #17 value of 1.5; use Georgia/Times only for captions and appropriate mathematical or document contexts. The separately generated PDF CV retains its LaTeX typography.

Do not add load-time entrance animations or broad `transition: all` rules. Geometry and initial state must be stable before first paint; animate only explicit interactions and only the properties that change. Give avatars explicit dimensions, reserve fixed icon slots, and prefer inline SVG for frequent footer controls. First-paint regression checks sample the masthead, sidebar/avatar, content, and footer icons under delayed CSS, JavaScript, and icon-font loading.

## Mathematics and document content

Use Markdown for prose and standard TeX math delimiters (`\(...\)` inline, `\[...\]` display). Shared MathJax macros are configured in `_includes/footer/custom.html`: `\NN`, `\ZZ`, `\QQ`, `\RR`, `\CC`, `\set{element}{condition}`, `\abs{x}`, `\norm{x}`, `\floor{x}`, and `\ceil{x}`. Semantic HTML wrappers for definitions, theorems, lemmas, proofs, and remarks are documented with examples in [MATH_WRITING.md](MATH_WRITING.md). Do not put untrusted HTML or TeX commands into content fields. Use the PDF embed include only when a browser preview is useful; always keep a direct PDF link.

## Development showcase and validation

The synthetic component showcase lives in `_styleguide/` and `_data/styleguide.yml`. It is built only by combining `_config.yml` with `_config.styleguide.yml`; the ordinary production build does not declare the collection. The showcase includes a representative Publications section rendered by the same dispatcher and presentation used by an activated section, with synthetic configuration and records, plus page-header control layouts and semantic surface samples in both themes. CI verifies both that the test build contains empty/single/multiple/long fixtures and variants and that production output contains none of the fixture strings or route.

Browser regression coverage runs against the test-config showcase. Test light and dark themes, responsive widths, keyboard focus, reduced motion, and existing production routes with Chromium, WebKit, and Firefox. Local or emulated testing must not be reported as physical iPhone testing.

## Extension policy

1. Check this document and `docs/FUTURE_SECTIONS.md` before adding a component or section.
2. Search for an existing component with the needed semantics; compose it with metadata, tags, links, and layout primitives where possible.
3. Add only the smallest new variant needed when the content structure is genuinely different.
4. Put shared behavior in components, not in section-specific CSS or JavaScript.
5. Preserve the existing visual baseline, all URLs and redirects, academic facts, ordering, accessibility, and CV generation. Remove legacy rules only after usage searches, generated-output checks, and visual/browser validation show they are obsolete.

## Deferred work

The current migration does not introduce a new front-end framework, custom Jekyll plugin, runtime section generator, citation database, or automatic publication-indexing service. See `docs/FUTURE_SECTIONS.md` for larger ideas that require a separate proposal.
