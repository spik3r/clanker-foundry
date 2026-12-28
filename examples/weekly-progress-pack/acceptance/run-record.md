# Observed run record

Run date: 2026-12-26. The source is fictional and pinned by SHA-256
`f3c648777fac28ea900f3fbc85d14212f7d4e2a7b601b24476bfa0d475398cb5`.
The example pins Foundry `448a3c57f58b9a5aed51fec33207e011f033a725`,
Tesserae `98bbd7abacfa333448c3b3a38c5250707a93e594`, Go `1.27.4`, and Node
`v24.24.0`. The pinned Go toolchain and module downloads were cached under each
temporary run directory.

## Commands and results

- `FOUNDRY=... TESSERAE=... NODE=... sh examples/weekly-progress-pack/scripts/run.sh` — passed from clean pinned checkouts. Native model validation, `foundrygen plan`, `generate`, and `check` passed for the architecture, process, two dashboards, and two reports. Two weekly periods rendered through the same dashboard template.
- `python3 examples/weekly-progress-pack/scripts/check_pack.py --pack ... --project ...` — passed source pin, independent expected values, source-to-model bindings, diagram relationships, dashboard and report contents, Word XML tables/headings, PDF Letter geometry and decoded visible text.
- Negative controls — changed facts with the old digest were refused before projection; a wrong process requeue edge failed independent acceptance; a stale generated dashboard returned the expected stale status without being repaired by `check`; clean regeneration passed.
- Replay — a second clean project on the same host produced byte-identical generated outputs and Tesserae views. This is not a second physical machine run.
- An independent exact-commit review found unsupported second-period comparability fields. The projector, accepted output tokens, and report model were corrected to omit cross-period comparisons; the pinned end-to-end run and all negative controls passed again.
- The same review found that the canary decision note was checked but not listed in the binding manifest. The manifest now declares the mapping to `progress.risksAndDecisions[0]`, and the independent checker requires it; the pinned end-to-end run passed after this correction too.
- `go -C modeling/diagram test -race -count=1 ./...` — passed with Go `1.27.4`.
- `go -C modeling/foundrygen test -race -count=1 ./...` — passed with Go `1.27.4` (69.8 seconds).
- `sh -n examples/weekly-progress-pack/scripts/run.sh`, Python AST parsing, and `git diff --check` — passed before final repository validation.

The PDF checker decodes the generated PDF text operators as UTF-16BE before
checking report content. A first strict raw-byte attempt rejected valid text;
the decoded-text implementation passed the final complete run.

## Review and limits

Independent acceptance and model reviews are recorded in
[review.md](review.md). The final independent review found no code correctness
blocker. Workstream acceptance still calls for reproduction on another clean
machine. Only same-host clean-project replay was available here, so that item
remains unverified and must not be treated as complete. PDF geometry and visible
text were inspected programmatically; no desktop Word/PDF visual review,
Google Docs import, or accessibility conformance is claimed. The current
profiles also do not bind a checked multi-figure bundle into the report.
