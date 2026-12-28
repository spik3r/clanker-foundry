Feature: preserve reviewed weekly engineering facts in generated projections

  Scenario: report the first fictional week without inventing evidence
    Given the approved facts for week-2026-12-20
    When the dashboard and progress report are generated
    Then CI is 18 total, 14 passed, 3 blocked, and 1 awaiting evidence
    And deployments are 6 planned, 4 successful, 1 rolled back, and 1 in window
    And 7 alerts include 6 acknowledgements within 15 minutes and 1 late alert
    And the canary expansion is blocked with a load-test owner decision open

  Scenario: reuse the same report and dashboard template for the next week
    Given the approved facts for week-2026-12-27
    When the dashboard and progress report are generated
    Then CI is 21 total, 17 passed, 2 blocked, and 2 awaiting evidence
    And deployments are 7 planned, 5 successful, 0 rolled back, and 2 in window
    And all 5 alerts were acknowledged within 15 minutes
    And booked test capacity does not imply a completed canary expansion

  Scenario: preserve the release gate relationship
    Given the reviewed release process
    When its BPMN and SVG are generated
    Then a failed gate returns to the work queue
    And the requeued work returns to request submission
    And a passed gate reaches canary before telemetry and the operator decision

  Scenario: reject stale projections after reviewed input changes
    Given an output generated from the reviewed facts for week-2026-12-20
    When the passed CI count changes while the literal source pin stays fixed
    Then source verification refuses the mismatch before projection
    And no output is rewritten

  Scenario: reject a valid but semantically wrong relationship
    Given the process acceptance literals are unchanged
    When the gate's no branch is changed to skip the work queue
    Then the independent relationship check fails
