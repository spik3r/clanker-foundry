# Publication pipeline roadmap

Start by proving a change in an existing consumer, not by generating a new
site or inventing a common schema. Build and review locally. Publishing is a
separate action. This plan extends the [consumer gates](consumer-pipeline-gates.md)
and [current direction](current-direction.md) without taking over existing claims.

## What each repository owns

| Concern | Owner | Reuse |
| --- | --- | --- |
| Content, routes, requirements | The consumer | The site's model where already used, or the blog's Markdown and Jekyll front matter. Do not add a second catalogue of posts. |
| Validation, generation and review | Foundry | A pinned producer, deterministic output checks and a separate literal acceptance suite. Keep generated files and observed results distinct. |
| Web and print presentation | [Tesserae](https://github.com/spik3r/tesserae) | Pinned tokens, scoped prose/components or an existing adapter. No authority over content, routing or Word/PDF conversion. |
| Terminal presentation | [Flexgo](https://github.com/spik3r/flexgo) | Layout and responsive widgets for an existing generated TUI. Foundry or the host still owns data, selection and command behaviour. |

Use one reviewed source for each content or behaviour domain, not one schema for
all domains. Keep expectations independently authored. A styling choice can be
pinned separately without duplicating the content model.

## Split work around the source, not the format list

1. Assign one owner to the model or content edit and freeze its revision, input
   assets, output inventory and separately reviewed expectations. Pin the
   producer, presentation dependency and needed converters.
2. Give workers read-only inputs and distinct write paths. For example, generate
   Markdown and HTML from the same documentation snapshot into two owned
   directories, or let a single writer emit both. Do not point two writers at
   the same output directory. A dependent task consumes the pinned successful
   output, not an evolving worktree.
3. An independent verifier checks structure/drift, exact input and output
   identities, then behaviour through the actual consumer. A deliberate fault
   outside generation should fail the relevant behaviour check. Record
   matching, divergent, stale and not run separately, with missing binding
   called out rather than assumed.
4. Keep integration and publishing decisions with the owner. Existing
   [Project Memory](../skills/project-memory/README.md) records exact claims and
   evidence but is not a lock. The optional [runtime](../runtime/README.md) only
   reserves declared resources for enrolled work in its authority. This plan
   does not activate a namespace or change authority.

## First trials

| Trial | Smallest useful proof | Stop before |
| --- | --- | --- |
| Website | Reproduce the existing homepage Blog link guard from the [portfolio source](https://github.com/spik3r/website/tree/e9eead35f95487967773d2137cd3a7ab088d9f00); check both Pages-source and Vite, then view Foundry's review for a deliberately hidden link. | Adding a second runner or claiming the packet binds compiled asset bytes. |
| Blog | In a scratch build of the [existing Jekyll blog](https://github.com/spik3r/blog/tree/7a6130e5d484b4fec1bd18946061e97f3ea1dfb8), try only the navigation from the [Tesserae Jekyll fixture](https://github.com/spik3r/tesserae/blob/52677fd9c6979d44da63907d14af737f83654922/jekyll/_includes/tesserae/article-footer.html). Leave fixture-only copy out. Require exact reciprocal links for a reviewed pair, omit unavailable links, cover root and /blog, and fail a corrupt rendered destination. Preserve posts, feed identities and canonicals. | Adopting the whole fixture footer, creating a second post model or publishing the experiment. |
| Docs and Markdown | Use the [Field Notes model](../skills/documentation-pipeline/README.md) for linked Markdown and HTML. Build on the [static overlay evidence](field-notes-static-evidence.md) with actual offline keyboard/focus, narrow table/code and print checks. Confirm checked HTML retains the same steps, figure caption and navigation. | Reworking Markdown, Word or PDF because an HTML theme changed. |
| Reports | Keep structured reports on the [report profile](../modeling/diagram/SECURITY-REPORT.md) and operational handbooks on the documentation profile. Use the existing editable/print converters. Verify the same reviewed facts, sections and unknowns in selected exports. Use a pinned Tesserae HTML view only if a named consumer needs it. | Adding a universal report schema, changing the export engines or claiming a Google Docs import comparison that was not run. |
| Terminal review | Replay the [generated TUI](../modeling/tui/README.md) once against the declared Flexgo version and once against pinned current source. Compare the same record selection, narrow help and resize inputs; keep module resolution receipts. | Repinning Flexgo or adding a new dashboard until a real difference or operator need justifies it. |

## First website receipt

On 2 December 2026 the unmodified portfolio runner at
`e9eead35f95487967773d2137cd3a7ab088d9f00` passed all six scenarios in both
local Pages-source and locked Vite 2.9.14 modes in Chrome 158, using Node 24.
A local CSS-only change hid the Blog link: the projection check and Vite build
still passed, but just `mobile-blog` diverged in both modes. The model and suite
digests were unchanged. Foundry `72840fa10d4190449b8b9c74595efa1a9ed5bf51`
rendered the divergent Vite packet as a **reported** result. The runner does
not authenticate build artefacts, and intercepted navigation records the
destination without contacting it. No live acceptance or deployment was done.
