# Documentation pipeline

Write the operational reference one audience returns to when they use or change
a system. Keep the source in JSON. Generate linked Markdown or HTML pages, or
collect the pages into one editable Word document or printable PDF.

## Try the example

Use Python 3.10 or later. Markdown needs only Python. HTML and Word also need
[Pandoc](https://pandoc.org/installing.html) on your PATH. PDF additionally needs
[Typst](https://github.com/typst/typst#installation). The sample has been checked
with Pandoc 3.14 and Typst 0.15.1. Keep converter and font versions consistent
when comparing exports across machines.

Each HTML, Word or PDF conversion uses a fresh Pandoc data directory and
isolated home/config paths. When no explicit reference is supplied, Pandoc
searches its user data directory for `reference.docx`; the clean default keeps
an unrelated file or extra `PANDOC_DATA_DIRS` entry from changing page style.
The renderer keeps Pandoc's built-in reference document as its default. This
does not standardize installed converter versions, fonts or viewer behavior.

From the repository root, run:

~~~sh
skill=skills/documentation-pipeline
python3 "$skill/scripts/docgen.py" validate "$skill/examples/field-notes.json"
python3 "$skill/scripts/docgen.py" build "$skill/examples/field-notes.json" \
  --out ./trail-status-preview
~~~

| Destination | Output |
| --- | --- |
| Code repository | Open `trail-status-preview/markdown/trail-status.md`. Keep the child Markdown files and *assets* beside it so relative links resolve. |
| Confluence | Use the Markdown pages as a handoff. Copy the content using the site's Markdown importer if available, or paste from a rendered preview. Create the matching child pages, attach the figures, and replace relative links with Confluence page links. |
| Blog | Open `trail-status-preview/html/trail-status.html`. Each page embeds its styles and figures. Keep sibling filenames together or update their links for the blog's routes. |
| Microsoft Word | Open *publication.docx*. The root and child pages form one editable document with headings, lists, tables and internal links. |
| PDF | Open *publication.pdf*. The root and child pages form one A4 document. |

Repeat --format to select outputs. For example,
--format markdown --format html builds those two only. The four values are
markdown, html, docx, and pdf. Choose a new output directory for each build.
The renderer validates the full model and prepares the selected exports before
making the directory available. It does not publish to a destination.

For a diagram that is hard to read on a phone, include HTML and add
`--html-diagram-downloads` to the build. Each diagram gets a link to its original
PNG or JPEG. The page works offline and keeps its existing preview, description
and caption. Links are hidden in browser print. Charts, images, default output
and the Markdown, Word and PDF export paths are unchanged. Each download link
adds a second base64 copy of the image (about one third larger than the binary
file); leave the option off if page size matters more. Check downloads in the
browser and hosting setup your readers use.

To try this without building Word or PDF, run from the repository root:

~~~sh
python3 skills/documentation-pipeline/scripts/docgen.py build \
  skills/documentation-pipeline/examples/field-notes.json \
  --format html --html-diagram-downloads --out ./trail-status-html
~~~

Open `trail-status-html/html/how-status-reaches-the-map.html` and select the
link starting with **Download full-size diagram:** to save `status-flow.png`.

Confluence's editor supports Markdown shortcuts. The paste and import options
depend on the editor and site, so check the links, tables and figures in the
published page preview. [Confluence Cloud Markdown shortcuts](https://support.atlassian.com/confluence-cloud/docs/available-markdown-commands/)

## Author a model

Copy the [starter model](assets/model.json). It starts with the questions a
reader asks during routine work and links to a procedure and a design rationale.
Replace the bracketed prompts and sample IDs with the terms readers use.
Keep the pages and sections that serve their tasks.

The [Field Notes example](examples/field-notes.json) shows how a coordinator
looks up trail status, publishes a change and finds out why drafts stay in the
workspace. Use the [authoring workflow](SKILL.md) to check relevance, chunking,
labelling and presentation before publishing.

- Set **profileVersion** to documentation/v1, **audience** to the reader role,
  and **readerTasks** to the jobs the guide covers. Audience and tasks stay in
  the source for author review. Optional **language** defaults to en.
- Give **pages** a single root. Every page has an **id**, **title**, one-sentence
  **summary** and **sections**. IDs are lowercase slugs such as send-update.
  Use **parent** on each child to name its parent ID. Order siblings as you want
  them to appear in navigation and the Word/PDF publication.
- Each section has a **heading** and **blocks**. Headings must be distinct within
  the page. The renderer supplies the Related pages heading for navigation.
- Keep figures beside the model or in a subdirectory. Treat page and asset
  paths as part of the source, since other project material may link to them.

| Block type | Fields beyond type | Use |
| --- | --- | --- |
| text | text | One paragraph or fact. |
| steps | items, an array of strings | An ordered procedure. |
| bullets | items, an array of strings | A collection without a fixed order. |
| table | columns and rows, with one string per cell | Comparable fields and decision rules. |
| code | language and code | A command or configuration example, reproduced as a fenced block. |
| figure | kind, path, alt and caption | A diagram, chart or image. Use a local lowercase PNG or JPEG path. |
| links | items, each with a label and an absolute HTTP(S) url | Named reader resources. |

Each collection must have at least one entry. Model text fields accept plain
text. Use separate blocks to signal structure. Keep code in code blocks and
store figures as images with alternative text and a visible caption. The
renderer checks structure, page relationships and media. Editorial review checks
the facts, wording and fit for the audience.

The shared [page template](assets/page.md.tmpl) controls title, summary, sections
and navigation. The [blog stylesheet](assets/blog.css) controls the HTML layout.
Change the model for content updates, and change the shared templates for
layout updates. Word and PDF use the converter's native document styles.
