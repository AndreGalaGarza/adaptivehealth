# G2 stopping point — 2026-12-01

## Scientific review

G2 is not approved. The available estimator technical evidence is documented in `evidence/T12-codex.md`, `evidence/T13-codex.md`, and `evidence/T14-G2-codex.md`. The T14 recorded full-suite log reports 1,150 passed; its SHA256 `beb9c4e48f37eed9f749c81b6a04f7a49e565e82f8e847cf4421ee2a2a23dec0` and the source/test hashes in the T14 packet were rechecked against the present working tree. No tests were rerun for this stopping point. The earlier T13 implementation and T14 audit were performed by Codex, not Claude.

The student supplied correct final IPW and DR answers for both examples and reported ChatGPT tutoring and corrective feedback. Independent human verification, signed calculations, and explicit G2 approval have not been supplied and cannot be inferred from those answers. The student must also review the relevant estimator, design, counterfactual and leakage evidence before any gate decision.

The student-approved sequencing amendment is referenced in PLAN and recorded in `evidence/G2-sequencing-proposal.md`. TEST-015's actual output-row exclusion check is deferred to T15; TEST-022's actual run/replication-context logging check is deferred to the first run boundary before T17's saved smoke. Both must be independently verified at T18/G4. Neither deferred portion has passed. TEST-035 validation.json and future TEST-045 CLI/output checks also remain required later. No final scientific acceptance or complete_core is possible with unresolved mandatory checks.

## Administrative status

Before the PLAN amendment, do-all recorded G1/G3 as approved and the T12/T13 imported technical records as reviewed. It had no T14 record. The supported T14 import was rejected by automatic approval review because it records a full PASS despite deferred requirements; it was not imported and that rejection must not be bypassed. The PLAN change makes do-all report earlier reviews stale because its pinned source changed; historical approvals are preserved but runner reconciliation and any necessary human re-attestations remain outstanding. The changed ledger and unrelated pre-existing files also require reconciliation. This record does not claim runner acceptance or G2 approval.

No T15 work has been started in this session. The student explicitly directed a stop at G2 or the closest truthful stopping point.
