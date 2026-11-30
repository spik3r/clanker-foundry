# Fictional example: an internal report includes an unnecessary field

This example uses training records only. It does not describe a real system or
give testing instructions. References are illustrative and are not live links.

## Intake

**Expected:** The export for the training reporting role omits the internal
review label. **Observed:** A saved sandbox export from the training role
included that label.

| ID | What it shows | Reference |
| --- | --- | --- |
| E-01 | The approved field list omits the review label. | Training spec excerpt, approved for the fictional programme and internal triage team |
| E-02 | One sandbox export includes the label for fictional records. | Redacted training excerpt, 2026-11-27 UTC, approved for the fictional programme and internal triage team |
| E-03 | The label is absent in a reviewed fixed sandbox export. | Training verification record, 2026-11-28 UTC, internal only |

No production, customer data or additional roles were checked.

## Private disclosure draft

**Sandbox report export includes an internal review label.** The approved
field list omits this label (E-01), but one export in the training environment
included it (E-02). The evidence covers fictional records in one sandbox role.
Production exposure and sensitivity are not established; severity is not
assessed. Please confirm whether the same field allowlist covers other
export variants. Draft only, not submitted.

## Internal triage brief

**Status:** Verification incomplete. **Owner:** Unassigned. **Next update:**
Not agreed.

**Decision:** Assign the reporting owner to review the field allowlist and
confirm which variants use it. E-01 and E-02 show a mismatch in one sandbox
role. No production or customer impact is established. Priority is pending
triage. Acceptance: the approved sandbox export omits the label and still
contains the required fields. The internal verification record E-03 shows the
label was omitted in one fixed sandbox build. Required-field preservation and
production coverage are still unverified, so the finding remains open.

## Fix verification note

The reviewed sandbox build omitted the label (E-03). Preservation of all
required fields was not recorded. Keep the finding open pending that check
and confirmation of the applicable production versions. Do not describe
E-03 as a production verification or share it in the private draft.

## Time-limited exception decision

The next training session needs a decision before required-field testing is
finished. **Request:** Defer sandbox verification until 2026-12-04 16:00 UTC.
Keep the export disabled for training users in the meantime. Production and
all other roles are out of scope. E-03 shows the label was omitted; complete
required-field preservation is still unknown. Alternatives: delay the session
or run it without exports.

**Decision:** Pending until the Reporting owner confirms the export is
disabled and Training Security records approval. In this fictional example
those conditions are then met and the approval is recorded on 2026-12-01 UTC.
Reporting checks the control on 2026-12-03 UTC. If the hold fails, Reporting
pauses the session and restores the hold. If the exception expires before
verification, Reporting leaves the export disabled. In either case, Reporting
escalates to Training Security. The finding stays open until the required
fields and applicable scope have been verified. No automatic renewal.
