# From rough notes to three audience-specific drafts

Fictional example. No real targets, attachments or reproduction details.

## Rough notes

> Private training environment, sample workspace only. Reviewed the
> notification settings. Saving with notifications off should keep them
> off. After reopening settings they displayed as on. E-01 is my redacted
> comparison screenshot, approved for the training leads, internal AppSec
> and the fictional programme, but not attached here. The UI observation
> is cleared for the same readers. Didn't check other workspaces. No
> severity rating, no owner assigned, no date agreed.
>
> E-02, internal AppSec only: the supplied log excerpt records zero
> matching in-app deliveries in that workspace during 09:00–09:15 UTC on
> 2026-11-27. No checks for other delivery channels or times. Still not
> sure if the saved value is wrong or if the UI only shows it wrong.

## Short professional summary for training leads

In the training workspace, notification settings displayed as enabled after
being saved as disabled. The notes reference comparison screenshot E-01, which
was not supplied. The information available to training leads does not
establish delivery impact or scope beyond that workspace.

## Internal security brief for AppSec

### Notification setting shows the wrong state in a training workspace

**Status:** Investigating. **Owner:** Unassigned. **Next update:** Not agreed.

**Decision requested:** Assign an owner to determine whether the saved setting
or only its display is wrong.

**What we know:** The reviewer observed the setting display as enabled after
saving it as disabled; the referenced screenshot E-01 was not supplied.
The cleared log excerpt E-02 records zero matching in-app deliveries for
that workspace from 09:00 to 09:15 UTC on 2026-11-27. That does not verify
delivery behaviour outside that interval or channel. Other workspaces were
not checked. Impact is not established; priority is pending triage.

**Response:** The owner should confirm the stored state and the applicable
notification behaviour. For closure, verify that the approved setting stays
disabled after saving and reopening and that the behaviour matches the
setting within the agreed scope. Keep raw evidence in the restricted record.

## Private disclosure draft

### Notification setting displays as enabled after being saved as disabled

Private draft for review.

**Scope:** Sample workspace in a fictional training environment.

**Summary:** A saved disabled setting should still display as disabled when
reopened. In the workspace reviewed, the reopened setting displayed as enabled.

**Observed evidence:** The notes reference redacted comparison screenshot E-01.
It was not supplied for review.

**Impact:** The observations establish a display mismatch, not whether the
stored state changed or notifications were sent. Other workspaces were not
checked. Severity: not assessed.

**Open items:** Clarify the stored-state behaviour and review E-01 before
relying on it. Evidence for delivery impact is not available for this draft.
