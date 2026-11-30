# Time-limited security exception: {{finding or control}}

Use this when the owner needs a decision to defer a fix or verification, or
temporarily operate with a known control gap. Copy it to a restricted workspace
and reference the existing [evidence intake](evidence-intake.md). It is not a
closure record or permission to share evidence outside the approved audience.

- Finding / evidence record: {{restricted reference and necessary evidence IDs}}
- Decision requested: {{what may continue or be deferred, and until when}}
- Scope: {{specific service, versions, environment and users; explicit exclusions}}
- Service owner / decision-maker: {{accountable team and authorised approver}}
- State: {{requested / approved / declined / expired / superseded}}

## Risk and options

- Confirmed effect: {{observed impact and supporting IDs, or not established}}
- Residual risk and unknowns: {{what remains possible under the proposed controls}}
- Alternatives: {{fix now, contain or pause, or time-box the exception; trade-offs}}

| Temporary control | Owner | Evidence or condition before approval |
| --- | --- | --- |
| {{specific measure}} | {{team}} | {{restricted evidence ID or not verified}} |

## Decision and return to normal

- Decision record: {{approver, decision, conditions and date; pending if absent}}
- Review by / expires: {{date and timezone for each; use precise time when needed}}
- End early if: {{control stops working, scope changes or new evidence raises risk}}
- At expiry or early end: {{who restores the agreed control or escalates, and how}}
- Exit evidence: {{fix or verification still needed and its owner; link the [verification record](fix-verification.md) when available}}

**Review rule:** Missing approval or unmet conditions mean it is not active.
An exception never renews itself or closes a finding. If it lapses, follow
the recorded fallback and escalate any request for a new decision.
