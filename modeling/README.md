# Modeling

This directory holds Foundry's model-driven generators. An author, human or AI,
writes a declarative model in JSON. A reviewed generator turns the model into
code or documents. The direction is in the
[generator pipeline plan](../docs/generator-pipeline-plan.md).

## Profiles

A profile is one bounded modeling language with one generator. It fixes which
models are valid and what the generator emits. A requirement the profile cannot
express is a gap to report, not something to work around in generated output.

[profiles.json](profiles.json) is the registry of profiles. For each profile it
gives a one-sentence summary, the generator, the profile document, the authoring
schema, example models, what is emitted and what the profile cannot express.
Read the registry first, then the profile document, then draft a model against
the schema. Go validation in the generator is authoritative; a schema pass is
only a first check.

| Profile | Generator | Summary | Profile document | Schema |
| --- | --- | --- | --- | --- |
| `record-browser/v1` | `tuic` | Read-only list and detail browser for a terminal, as a Go package. | [PROFILE.md](tui/PROFILE.md) | [schema](tui/authoring/record-browser-v1.schema.json) |
| `json-boolean/v1` | `jsonvalidator` | Boolean predicate over parsed JSON, emitted as Go and TypeScript functions. | [PROFILE.md](jsonvalidator/PROFILE.md) | [schema](jsonvalidator/authoring/json-boolean-v1.schema.json) |
| `lifecycle/v1` | `lifecyclegen` | Finite task lifecycle with guards, transitions and ordered effects, as a Go reducer with views. | [README](lifecycle/README.md) | [schema](lifecycle/authoring/lifecycle-v1.schema.json) |
| `process-diagram/v1` | `diagramgen` | Business-process diagram of lanes, events, tasks, gateways and flows, as SVG and BPMN-style XML. | [PROFILE.md](diagram/PROFILE.md) | [schema](diagram/authoring/process-diagram-v1.schema.json) |
| `flowchart/v1` | `diagramgen` | Basic, swimlane, workflow and code flowcharts with plain or themed SVG output. | [PROFILE-FLOWCHART.md](diagram/PROFILE-FLOWCHART.md) | [schema](diagram/authoring/flowchart-v1.schema.json) |
| `dashboard/v1` | `diagramgen` | Dashboard of stat tiles, bar and line charts and tables over small embedded datasets, as one self-contained HTML file or as a Solid component with a style sheet. | [DASHBOARD.md](diagram/DASHBOARD.md) | [schema](diagram/authoring/dashboard-v1.schema.json) |
| `security-report/v1` | `diagramgen` | Dependency remediation progress or one vulnerability finding from reviewed facts, as Word, Markdown and PDF. | [SECURITY-REPORT.md](diagram/SECURITY-REPORT.md) | [schema](diagram/authoring/security-report-v1.schema.json) |
| `sequence-diagram/v1` | `diagramgen` | UML-style sequence diagram of participants, messages, notes and alt, opt and loop frames, as SVG. | [SEQUENCE.md](diagram/SEQUENCE.md) | [schema](diagram/authoring/sequence-diagram-v1.schema.json) |
| `architecture-diagram/v1` | `diagramgen` | Logical system map of actors, services, data stores and external dependencies, as SVG. | [ARCHITECTURE.md](diagram/ARCHITECTURE.md) | [schema](diagram/authoring/architecture-diagram-v1.schema.json) |
| `class-diagram/v1` | `diagramgen` | UML-style class diagram of classes, interfaces, enums and seven kinds of relation, as SVG. | [CLASS.md](diagram/CLASS.md) | [schema](diagram/authoring/class-diagram-v1.schema.json) |
| `research-page/v1` | `diagramgen` | Fixed text of a research page (title, purpose, status, bottom line, section headings, method list) as a Solid component that renders one host's page shell, with named slots for the hand-written interactive parts. | [RESEARCHPAGE.md](diagram/RESEARCHPAGE.md) | [schema](diagram/authoring/research-page-v1.schema.json) |

A profile entry may also have a `cases` member: the format of its expectation
literals, a document, a schema, a runner command and examples. Today only
`record-browser/v1` has one: [record-browser-cases/v1](tui/CASES.md), checked
with `tuicases` (`validate` reads the files; `check` builds and runs the
generated browser). Cases are bound to the model's canonical digest and are
refused when the model changes. `tuicases` is not a generator and is not in
[generators.json](gencontract/generators.json).

The harness's own `reference/v1` generator exists to test the contract and is
not listed.

## Contract and harness

All generators follow the [generator contract](CONTRACT.md): `validate`,
`generate` and `check` commands, an identity line, a manifest and drift
detection. `validate MODEL` is the command to check a draft model; it exits 0
for an accepted model and 2 for a refused one.

The [conformance harness](gencontract/README.md) builds each generator listed in
[generators.json](gencontract/generators.json) and checks it against the
contract. A test there also keeps `profiles.json` consistent with that registry
and with the files it names.

## Using generators in a project

[foundrygen](foundrygen/README.md) is the project entrypoint. A project lists
its models and outputs in `foundry.json`; `foundrygen generate` rebuilds the
outputs and `foundrygen check` fails when any output has drifted from its model.

## Adding a profile

Add a generator to [generators.json](gencontract/generators.json), then add one
entry to [profiles.json](profiles.json) with a profile document, an authoring
schema and at least one example. List only limits that the profile document or
validator states. Give the schema a test that compares its verdicts
with the generator's `validate` exit code, as the tests in `tui/authoring`,
`jsonvalidator/authoring` and `diagram/authoring` do.
