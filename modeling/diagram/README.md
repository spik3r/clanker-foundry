# Diagram generator

`diagramgen` turns a reviewed JSON model into a picture. A person or an AI drafts
the model; the generator draws it the same way every time. It follows the
[Foundry generator contract](../CONTRACT.md) and is listed in the
[conformance registry](../gencontract/generators.json).

The generator picks a profile by the model's `profileVersion`:

- [`process-diagram/v1`](PROFILE.md): a BPMN-style process diagram with lanes,
  tasks, events and gateways, as SVG and BPMN XML.
- [`flowchart/v1`](PROFILE-FLOWCHART.md): basic, swimlane, workflow and code
  flowcharts, as standalone SVG.
- [`dashboard/v1`](DASHBOARD.md): stat tiles, bar and line charts and tables
  over small embedded datasets, as one self-contained HTML file.
- [`security-report/v1`](SECURITY-REPORT.md): dependency remediation progress
  or one vulnerability finding, as Word, Markdown and PDF.
- [`sequence-diagram/v1`](SEQUENCE.md): a UML-style sequence diagram of
  participants, messages, notes and alt, opt and loop frames, as SVG.
- [`class-diagram/v1`](CLASS.md): a UML-style class diagram of classes,
  interfaces, enums and seven kinds of relation, as SVG.
- [`architecture-diagram/v1`](ARCHITECTURE.md): a logical map of actors,
  services, stores and dependencies, as SVG.
- [`research-page/v1`](RESEARCHPAGE.md): the fixed text of a research page as a
  Solid component with named slots for the hand-written parts. Shaped around one
  host's page outline.

See the [generation examples](../../docs/generation-examples.md) for sample
models, rendered previews and the Tesserae handoff.

Other profiles can be added as sibling packages that implement
`contract.Profile`.

For a new diagram, copy a [reviewed starter](../../templates/diagrams/README.md).

For recurring reports, [reuse a reviewed dashboard with fresh data](REPORT-BINDING.md)
using `diagramgen bind TEMPLATE DATA` before generation.
For printable remediation updates or vulnerability findings, the
[security report profile](SECURITY-REPORT.md) generates Word, Markdown and PDF together.

Model JSON requires valid UTF-8 and paired Unicode surrogate escapes in keys
and values. The shared scanner refuses lone or broken surrogate escapes before
profile decoding. Valid pairs, explicit U+FFFD and escaped literal backslashes
keep their text. The binding and Tesserae export paths use the same check.

## Run it

Go 1.27.4 is required.

```sh
cd modeling/diagram
go run ./cmd/diagramgen validate examples/order.json
go run ./cmd/diagramgen generate examples/order.json /tmp/order-diagram
go run ./cmd/diagramgen check examples/order.json /tmp/order-diagram
go test -race -count=1 ./...
```

For flowcharts, see the profile guide and its four examples. The generator emits
`diagram.svg`, `model.json` and the manifest; it does not emit BPMN XML.

`generate` needs an `OUT` that does not exist yet. `check` reports drift and
changes nothing. Exit codes are 0 success, 1 failure, 2 refused, 3 drift.

## Compare architecture versions

```sh
go run ./cmd/diagramgen diff before.json after.json
```

Both inputs must be valid `architecture-diagram/v1` models with the same root
ID. The command writes one JSON line to stdout without generating or modifying
any files. For example, an unchanged model reports
`{"changes":[],"nodeOrderChanged":false}`. A change is a successful comparison,
not a drift error.

`changes` lists title edits and node or directed link additions, removals and
field edits. Entries are grouped by entity type, then sorted by stable ID. A
changed ID is a removal and an addition, not an inferred rename. JSON formatting,
object key order and link array order are ignored. `nodeOrderChanged` reports only
a change in the relative order of nodes present in both versions. An insertion
or removal alone does not count as a reorder.

## What it writes

- `diagram.svg`: the picture. Inert: no script, no external reference.
- `diagram.bpmn`: BPMN-style XML for `process-diagram/v1` only.
- `model.json`: the canonical model.
- `foundry-manifest.json`: file hashes and the generator identity.

For a `flowchart/v1` model the files are `diagram.svg`, `model.json` and the
manifest. It does not emit `diagram.bpmn`. For a `dashboard/v1` model the files
are `dashboard.html`, `model.json` and the
manifest, or `Dashboard.jsx`, `dashboard.css`, `model.json` and the manifest
when the model says `"target": "solid"`; see the dashboard section below. For a
`research-page/v1` model they are `ResearchPage.jsx`, `slots.json`, `model.json`
and the manifest.

Generated examples sit under [examples/generated](examples/generated), one
directory per model: [order](examples/order.json), [parallel](examples/parallel.json)
and [rework](examples/rework.json) (a loop back to an earlier step), plus the
dashboard models [ops-dashboard](examples/ops-dashboard.json),
[sales-dashboard](examples/sales-dashboard.json) and
[minimal-dashboard](examples/minimal-dashboard.json), and the Solid target
[ops-dashboard-solid](examples/ops-dashboard-solid.json), and the research page
[evidence-atlas-page](examples/evidence-atlas-page.json). A test regenerates them
and compares bytes.

To check the BPMN files with bpmn-moddle (opt-in, not in CI), see [verify](verify/README.md).

## Dashboards

`dashboard/v1` models hold datasets and widgets: `stat`, `bar`, `line` and
`table`, arranged in rows of up to four. The output is `dashboard.html`: inline
CSS, inline SVG charts, no script, no external reference, light and dark themes,
one column on narrow screens. With `"target": "solid"` the output is instead a
SolidJS component, `Dashboard.jsx`, and a `dashboard.css` that takes its colours
and spacing from the host app's custom properties. Chart axes and coordinates are computed with
integer arithmetic, so output is byte-stable. Try it:

```sh
go run ./cmd/diagramgen validate examples/ops-dashboard.json
go run ./cmd/diagramgen generate examples/ops-dashboard.json /tmp/ops-dashboard
```

Input, number rules, canonical encoding, chart rules and what a dashboard
cannot express are in [DASHBOARD.md](DASHBOARD.md). The
[schema](authoring/dashboard-v1.schema.json) helps an editor; Go validation
decides.

## UML-style diagrams

`sequence-diagram/v1` and `class-diagram/v1` write `diagram.svg`, `model.json`
and the manifest. The pictures are UML-style: each profile document lists the
notation it draws and claims no UML conformance beyond that list. Examples:
[checkout-sequence](examples/checkout-sequence.json),
[retry-sequence](examples/retry-sequence.json),
[orders-class](examples/orders-class.json) and
[plugins-class](examples/plugins-class.json).

```sh
go run ./cmd/diagramgen generate examples/orders-class.json /tmp/orders-class
```

Input, validation, canonical encoding, what is drawn, what it cannot express and
known layout limits are in [SEQUENCE.md](SEQUENCE.md) and [CLASS.md](CLASS.md).
The schemas ([sequence](authoring/sequence-diagram-v1.schema.json),
[class](authoring/class-diagram-v1.schema.json)) help an editor; Go validation
decides.

## Research pages

`research-page/v1` models hold the text that the research pages of one SolidJS
app repeat in the same outline: title, purpose, status, bottom line, section
headings and the method list. The output is `ResearchPage.jsx`, which renders the
host's page shell with that text as string literals and leaves each interactive
or computed part to a named slot the host fills, plus `slots.json` listing the
slots. It imports only from one host adapter module and `solid-js`. The profile
is shaped around that one outline and is not a general page generator. Try it:

```sh
go run ./cmd/diagramgen validate examples/evidence-atlas-page.json
go run ./cmd/diagramgen generate examples/evidence-atlas-page.json /tmp/evidence-atlas-page
```

Input, validation, canonical encoding, the adapter contract and what it cannot
express are in [RESEARCHPAGE.md](RESEARCHPAGE.md). The
[schema](authoring/research-page-v1.schema.json) helps an editor; Go validation
decides. The example is [evidence-atlas-page](examples/evidence-atlas-page.json).

## Change a diagram

Edit the model, then regenerate into a new directory and replace the old output.
Never edit `diagram.svg`, `diagram.bpmn`, `dashboard.html`, `Dashboard.jsx`, `dashboard.css`, `ResearchPage.jsx`, `slots.json` or `model.json` by hand; `check` reports
the edit as drift. The [schema](authoring/process-diagram-v1.schema.json) helps
an editor, but the Go validation decides.

## Limits

- Layout is a fixed, simple algorithm. It is correct and stable, not elegant:
  diagrams are wide and tall, and lines cross. There is no manual positioning;
  to change the picture, change the model.
- A flow leaves a gateway at the top, bottom or right depending on where its
  target is, and its label sits on the first stretch that belongs to that flow
  alone. A gateway has nine exits; flows beyond that share one.
- Label wrapping counts characters. It does not measure fonts. Class relation
  labels move to a free baseline when a taller neighboring class blocks their
  nearby positions.
- BPMN output is a subset and claims no conformance. See [PROFILE.md](PROFILE.md).
- Tests parse the SVG and check structure and geometry. They do not show that a
  picture reads well. A person should look at the rendered picture before
  relying on it.
