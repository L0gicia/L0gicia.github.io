# Mathematical Writing Conventions

Use these conventions in long-form mathematical notes and project details. Keep notation readable in source, meaningful to screen-reader users where practical, and portable through the existing Jekyll/MathJax build.

## Inline and display math

- Inline expressions: `\(f : X \to Y\)`.
- Display equations: `\[a^2 + b^2 = c^2\]`.
- Use `\begin{align}...\end{align}` for aligned derivations; avoid manual spaces for equation layout.
- Break very wide equations into aligned lines. The shared `.academic-math .math-block` wrapper allows horizontal overflow where needed.
- Use descriptive prose around equations; do not rely on color alone to convey meaning.

## Shared macros

Macros are defined once before the existing MathJax script in `_includes/footer/custom.html`:

| Macro | Meaning | Example |
|---|---|---|
| `\NN`, `\ZZ`, `\QQ`, `\RR`, `\CC` | Standard number sets | `\(n \in \NN\)` |
| `\set{x}{P(x)}` | Set-builder notation | `\(A = \set{x}{x > 0}\)` |
| `\abs{x}`, `\norm{x}` | Absolute value and norm | `\(\abs{z} = \norm{z}\)` |
| `\floor{x}`, `\ceil{x}` | Floor and ceiling | `\(\floor{x} \leq x \leq \ceil{x}\)` |

Add a macro centrally only if it is broadly reusable and does not conflict with standard TeX/MathJax commands. Keep prose in ordinary Markdown; the CV generator escapes ordinary text and preserves balanced `$...$` or `\(...\)` expressions.

## Definitions and theorem-like statements

Use a visible label plus a semantic wrapper so statements stay understandable without custom styling:

```html
<p class="math-statement"><span class="math-statement__label">Definition.</span>
  A group is a set equipped with an associative operation, an identity, and inverses.</p>

<p class="math-statement"><span class="math-statement__label">Theorem.</span>
  State the theorem in complete prose, then include its hypotheses and conclusion.</p>

<p class="math-statement"><span class="math-statement__label">Lemma.</span>
  State the supporting result.</p>

<p class="math-statement"><span class="math-statement__label">Remark.</span>
  Give interpretation or a useful limitation.</p>

<p class="math-proof"><strong>Proof.</strong> Explain each inference and cite any result used.
  <span aria-label="End of proof">\(\square\)</span></p>
```

Use ordered headings and standard Markdown lists for multi-step proofs. Cite sources with descriptive inline links and a references list; do not use color or an unexplained symbol as the sole citation cue. Do not claim the embedded math renderer is a tagged-PDF or screen-reader math solution; MathJax rendering varies by assistive technology.

Set `mathematical: true` on an academic record to apply the shared readable measure and statement styles. The same markup works with the ordinary content flow and does not need section-specific CSS.

## Enabling the renderer

MathJax is loaded only for pages that contain TeX requiring browser rendering. Set `mathjax: true` in that page's front matter; the CV page is the reference example. Ordinary pages do not contact the MathJax CDN. Keep TeX source readable when the external renderer is unavailable, and use the shared macros configured in `_includes/footer/custom.html`. A site-wide override is available through `mathjax: true` in `_config.yml` only when a documented site-wide need is established.
