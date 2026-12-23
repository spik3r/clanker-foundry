# Dashboard authoring

Create a repeatable numerical dashboard, not a hand-written chart from guessed
numbers. Use `dashboard-authoring` with
[the existing skill installation](../../docs/getting-started.md), or point the
agent at this skill's real path in a reviewed Foundry checkout.

> Use dashboard-authoring to present these reviewed monthly counts as a
> dashboard. Compare like-for-like categories, preserve unknown values, and
> deliver a checked standalone HTML preview.

## Choose the output

| Request | Supported route |
| --- | --- |
| A comparison or ordered trend | [Dashboard model](../../modeling/diagram/DASHBOARD.md) with bar or line charts and optional stats and tables |
| A new period with a fixed layout | [Bind existing template and fresh data](../../modeling/diagram/REPORT-BINDING.md) |
| Standalone offline browser page | Native `dashboard.html` |
| A component for an existing Solid host | Explicit `target: "solid"`; `Dashboard.jsx` and `dashboard.css` |
| Browser comparison using shared presentation | [Tesserae view export and render](../../modeling/diagram/TESSERAE.md#dashboard-charts-and-diagram-views) |
| A graph of systems and dependencies | [Logical architecture diagram](../../modeling/diagram/ARCHITECTURE.md), not a dashboard |
| A security progress report or single finding in Word, Markdown and PDF | [Security-report model](../../modeling/diagram/SECURITY-REPORT.md), not a dashboard export |
| A linked reference or guide in Markdown, HTML, Word or PDF | [Documentation pipeline](../documentation-pipeline/README.md) with its separately documented Python renderer |

Use the [registry](../../modeling/profiles.json) and the profile documentation
for the supported shapes and limits. An unsupported chart or data source
requires a separate decision, not a silently approximated output.

## Try a checked dashboard

Run this Bash block from the root of a trusted Foundry checkout at the
reviewed revision, with Go 1.27.4 on PATH for these examples. It uses fictional
data, creates only a disposable preview and does not install skills or
publish anything. Use the toolchain documented for your chosen revision.

~~~bash
(
  set -euo pipefail
  umask 077
  export GOENV=off GOFLAGS= GOWORK=off GOTOOLCHAIN=local
  foundry="$(pwd -P)"
  if [[ "$(go env GOVERSION)" != go1.27.4 ]]; then
    printf 'Use Go 1.27.4 for this example.\n' >&2
    exit 1
  fi
  work="$(mktemp -d)"
  go -C "$foundry/modeling/diagram" build -mod=readonly \
    -o "$work/diagramgen" ./cmd/diagramgen
  model="$foundry/modeling/diagram/examples/ops-dashboard.json"
  "$work/diagramgen" validate "$model"
  "$work/diagramgen" generate "$model" "$work/native"
  "$work/diagramgen" check "$model" "$work/native"
  "$work/diagramgen" tesserae-view "$model" > "$work/view.json"
  printf 'Open %s/native/dashboard.html\n' "$work"
  printf 'Tesserae presentation model: %s/view.json\n' "$work"
)
~~~

Open the native output and compare the charts with the source model. For the
Monday bar pair, expect 120 orders placed and 96 shipped. The line chart
shows shipped orders, not placed orders. The Tuesday shipped value is 130.
Confirm the same values and reading order in the detail table. Check labels
and the complete values at narrow and wide widths. The block writes a Tesserae
presentation model, not a rendered Tesserae page; use the linked guide if that
view is requested.

For your own report, copy the example model into your project, replace the
fictional content with reviewed data and repeat validation, generation and
check in a fresh output directory. For a fixed recurring layout, the
[binding example](../../modeling/diagram/examples/remediation/README.md)
shows two fictional periods using the same template. Review the full payload
against each period's original source before binding rather than treating the
previous report as the source. Retain the template and payload for replay.

Keep the source model as the single authored definition of generated content.
For maintained projects use the existing
[pinned generator workflow](../../modeling/foundrygen/README.md), and separately
record confirmation of the template/payload relationship, source comparisons,
host integration (if any) and visual acceptance. A passing `check` establishes
bundle consistency only.
