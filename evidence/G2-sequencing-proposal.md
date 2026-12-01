# G2 sequencing amendment — student approved

On 2026-12-01 the student explicitly approved the sequencing proposal conditional on preserving every scientific acceptance criterion, tracking deferred tests, and never marking unexecuted tests passed. This approved project sequencing amendment supplements PLAN and SPEC; it is not evidence of a G2 pass and does not change scientific formulas, methods, or final acceptance criteria.

PLAN G2 requires TEST-010–022 before T15, while SPEC TEST-015 requires checking emitted rows and TEST-022 requires run/replication context in the log. The actual replication/output and failure-logging surfaces do not yet exist. A mock could check its own behavior but cannot validate those future surfaces.

Approved narrow sequencing change:

1. At G2, require all existing estimator-level deterministic, typed-error, exclusion, leakage and provenance fixtures to pass, plus both independently calculated and signed IPW/DR examples and explicit student gate approval. Record the output-row part of TEST-015 and run-context-log part of TEST-022 as deferred, not passed. No formula, estimator, scientific criterion or human review is waived.
2. At T15, verify on the actual replication path that only the three approved estimator IDs appear and no extra estimate rows are emitted. Implement and exercise typed-failure logging with run/replication context at the first actual run boundary; verify it before the first saved smoke run in T17. Record each result against TEST-015/022.
3. T18/G4 must independently verify both actual-surface checks and the failure-injection artifact; any failure blocks G4 and all later work until corrected and retested. TEST-035 validation.json and the future CLI/output parts of TEST-045 remain required at their respective later stages. No complete_core or scientific acceptance is possible with unresolved mandatory checks.

This amendment changes sequencing only. T15 remains blocked until the other G2 conditions and explicit student G2 approval are recorded; it does not replace either. The student has independently instructed that T15 must not be started in the current session.
