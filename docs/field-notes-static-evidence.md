# Field Notes: Tesserae token portability

This is a static export comparison, not approval to adopt a theme. It records
one part of the optional Field Notes check in
[Current Direction](current-direction.md).

- Foundry: `2916ee3ea5ba53dc078460e674ac917fa0856481`. Inputs are
  `skills/documentation-pipeline/examples/field-notes.json` (Git blob
  `89ab1cfe7cd315d6f22c01c1623219ac12464234`) and its
  `status-flow.png` (Git blob `7bae7624dec76003a182bd337b765eb702b5cafc`).
- Tesserae: `de9260aed184c78e8e1c61595d6d6cba5a305484`,
  `themes/tokens.css` (Git blob `34967815e59e36d10f6412b5738ba95a05812803`).
- Toolchain: Pandoc 3.9.0.2. In scratch space, use the pinned
  `scripts/docgen.py`, `assets/page.md.tmpl`, and `assets/blog.css` relative
  to the Foundry documentation-pipeline skill.

```sh
python3 scripts/docgen.py build examples/field-notes.json --format html --format markdown --out baseline
python3 scripts/docgen.py build examples/field-notes.json --format html --format markdown --out repeat
diff -rq baseline repeat
# Append the pinned Tesserae themes/tokens.css to the scratch assets/blog.css,
# followed by the five-variable bridge below.
python3 scripts/docgen.py build examples/field-notes.json --format html --format markdown --out candidate
diff -rq baseline/markdown candidate/markdown
```

```css
:root {
  --text: var(--ts-text);
  --heading: var(--ts-text);
  --line: var(--ts-border);
  --surface: var(--ts-soft);
  --link: var(--ts-accent);
}
```

The baseline reproduced byte-for-byte; candidate Markdown matched the baseline.
A separate HTML parser compared tag order, attributes, IDs, text and links
outside the style elements for all three pages. All four relative links resolved
inside the bundle. The image caption and accessible label matched. Decoding the
embedded PNG gave the exact source bytes (SHA-256
`16a67331eaf10e0dcce8291378f6c43de612fe8430ef1cdc1041801fc25a6315`).
The verifier rejected three independent mutations: a broken link, changed
caption text and a changed byte in the image data.

Browser rendering, offline interaction, visible focus, narrow layouts,
contrast and print were **not run**. Word and PDF were not regenerated.
The optional check remains open. No renderer, stylesheet, model or output
contract changed.
