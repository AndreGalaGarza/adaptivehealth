"""Execute the checks behind each mandatory SPEC TEST ID and write ``evidence_v1`` JSON.

``python tools/core_evidence.py --out results/<name>.json`` (clean committed tree required).
Every entry records a command that was really run here and its real exit code; a node that
fails, skips or selects nothing is recorded as ``fail``. IDs executed by ``core_run`` itself
and post-core deliverable IDs are not written.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = str(ROOT / ".venv" / "bin" / "python")

DGP, LOG, OLS = "tests/test_dgp.py", "tests/test_policies_logging.py", "tests/test_ols_estimators.py"
IND, PIPE, T18 = "tests/test_independence.py", "tests/test_pipeline_reproducibility.py", "tests/test_t18.py"
MET, T16 = "tests/test_metrics.py", "tests/test_t15_t16_reconstructed.py"
SCOPE, FAILI = "tests/test_scope_exclusions.py", "tests/test_failure_integration.py"


def _n(path: str, *names: str) -> list[str]:
    return [f"{path}::{name}" for name in names]


# TEST ID -> (what was checked, pytest node ids)
CHECKS: dict[str, tuple[str, list[str]]] = {
    "TEST-001": ("exact policy/estimator registries; forbidden identifiers refused",
                 _n(LOG, "test_policy_registry_is_exact")
                 + _n(PIPE, "test_registries_are_exact", "test_forbidden_identifiers_are_rejected",
                      "test_forbidden_options_are_unknown_keys") + [SCOPE]),
    "TEST-002": ("hand-table conditional mean and effect cells",
                 _n(DGP, "test_frozen_constants_match_config", "test_conditional_mean_hand_table",
                    "test_treatment_effect_cells_do_not_depend_on_c1", "test_mean_bounds_are_8_and_30",
                    "test_non_integer_c1_uses_exact_affine_form")),
    "TEST-004": ("beta shapes and moment identities",
                 _n(DGP, "test_moment_hand_values", "test_moment_identities_from_beta_shapes_on_full_range",
                    "test_invalid_beta_shapes_are_rejected")),
    "TEST-006": ("exact logger enumeration, observed-action propensity",
                 _n(LOG, "test_probability_columns_by_context", "test_every_context_action_cell",
                    "test_action_threshold_is_strictly_below_e1",
                    "test_unconditional_e1_is_not_the_observed_denominator",
                    "test_frozen_logger_constants_match_config")
                 + _n(IND, "test_unequal_observed_action_propensity_cells", "test_balanced_logged_propensity_is_half")),
    "TEST-008": ("fixed policies on mixed and permuted contexts",
                 _n(LOG, "test_actions_match_specification", "test_available_depends_only_on_c2",
                    "test_fixed_policies_ignore_every_covariate", "test_probabilities_are_one_hot_in_a0_a1_order",
                    "test_row_order_is_preserved_under_permutation")),
    "TEST-009": ("analytic truths 16/19/19.5 against independent four-cell integration",
                 _n(DGP, "test_truth_matches_spec_and_independent_four_cell_integration",
                    "test_truth_matches_production_mu_and_policy_on_cell_grid", "test_ordered_contrasts",
                    "test_truth_uses_no_data_and_is_invariant", "test_sample_oracle_average_is_not_the_truth")),
    "TEST-010": ("hand-written 7/5 column designs",
                 _n(OLS, "test_feature_order_matches_frozen_config", "test_design_equals_hand_written_matrix",
                    "test_reduced_omits_exactly_the_two_interactions", "test_interactions_follow_the_supplied_actions")),
    "TEST-011": ("noiseless recovery, rank-deficient rejection, independent QR comparison",
                 _n(OLS, "test_noiseless_fit_recovers_coefficients", "test_rank_deficient_fit_fails_without_fallback",
                    "test_solver_rejects_singular_hand_design", "test_ill_conditioned_full_rank_fit_is_flagged_not_failed",
                    "test_simulated_train_fit_matches_independent_qr", "test_no_inverse_or_penalized_solver_in_source")),
    "TEST-012": ("counterfactual interaction rebuild and policy indexing",
                 _n(OLS, "test_t11_counterfactual_hand_values_and_policy_indexing")),
    "TEST-013": ("train-only fitting and role/lineage barriers",
                 _n(OLS, "test_fit_uses_only_train_rewards", "test_fit_rejects_evaluation_batch")
                 + _n(IND, "test_role_barriers", "test_swapped_or_same_role_pairs_are_rejected",
                      "test_training_data_cannot_be_relabelled_across_types", "test_same_data_in_both_roles_is_rejected")),
    "TEST-014": ("evaluation reward perturbation leaves fits/predictions unchanged",
                 _n(IND, "test_t11_reward_perturbation_and_lineage")),
    "TEST-015": ("unsupported estimators rejected and absent from actual output rows",
                 _n(T16, "test_t15_actual_output_exclusions", "test_t15_replication_rows_and_independent_estimates")
                 + _n(PIPE, "test_forbidden_identifiers_are_rejected") + [SCOPE]),
    "TEST-016": ("hand IPW with denominator n, unnormalized",
                 _n(OLS, "test_t12_hand_unequal_and_hajek", "test_t12_balanced_and_unclipped")),
    "TEST-017": ("unequal-propensity weight vector 1.25/5, balanced 2",
                 _n(OLS, "test_t12_hand_unequal_and_hajek", "test_t12_balanced_and_unclipped")),
    "TEST-018": ("hand DR scores", _n(OLS, "test_t13_hand_scores_and_out_of_range")),
    "TEST-019": ("fitted full/reduced DR against independent score audit",
                 _n(OLS, "test_t13_fitted_policies_and_rejections")
                 + _n(T18, "test_nine_estimates_match_independent_formulas_and_fixed_truth")),
    "TEST-020": ("invalid propensity and target rejection",
                 _n(OLS, "test_t12_invalid_propensity_rejected_before_division", "test_t12_invalid_target_rejected")
                 + _n(IND, "test_invalid_propensity_values_are_rejected", "test_wrong_logged_propensity_is_rejected",
                      "test_using_e1_for_action_zero_is_rejected", "test_e1_equal_to_one_is_rejected")
                 + _n(T18, "test_zero_propensity_after_valid_replication_fails_closed")),
    "TEST-021": ("no clipping of predictions or estimates",
                 _n(OLS, "test_t11_no_clipping", "test_t12_balanced_and_unclipped", "test_t13_hand_scores_and_out_of_range")),
    "TEST-022": ("typed rejection of malformed inputs with contextual run failure log",
                 [FAILI] + _n(OLS, "test_malformed_design_inputs_are_rejected", "test_malformed_ols_designs_are_rejected",
                              "test_t12_nan_reward_and_train_rejected")
                 + _n(IND, "test_misaligned_shapes_are_rejected", "test_wrong_context_columns_are_rejected",
                      "test_invalid_values_are_rejected", "test_error_carries_run_context")
                 + _n(T18, "test_rank_deficient_train_fixture_late_in_plan_fails_closed")),
    "TEST-024": ("nine rows share one evaluation split",
                 _n(T18, "test_nine_rows_reference_one_evaluation_split", "test_pairing_audit_detects_regenerated_evaluation_data")),
    "TEST-025": ("stream-key uniqueness and order invariance",
                 _n(PIPE, "test_literal_spawn_keys_and_split_ids", "test_full_planned_grid_keys_are_unique_and_exact",
                    "test_core_grid_keys_are_unique_and_balanced_only", "test_mapping_is_invariant_to_iteration_order",
                    "test_draws_are_invariant_to_creation_and_consumption_order", "test_stream_code_has_no_fragile_seeding")),
    "TEST-026": ("same-key replay and different-seed difference",
                 _n(PIPE, "test_same_key_replays_identically", "test_different_base_seed_gives_different_draws",
                    "test_each_key_component_gives_different_draws", "test_streams_ignore_and_do_not_touch_global_rng")
                 + _n(T18, "test_saved_smoke_replays_byte_identically")),
    "TEST-027": ("hand-scored bias/variance/RMSE/MCSE",
                 _n(MET, "test_hand_scored_three_replication_cells", "test_zero_bias_and_zero_error_cells",
                    "test_variance_denominator_is_b_minus_one_not_b")),
    "TEST-028": ("RMSE decomposition identity",
                 _n(MET, "test_rmse_identity_and_independent_recomputation_larger_b", "test_rmse_is_not_sd_when_biased")),
    "TEST-029": ("MCSE uses replication count", _n(MET, "test_mcse_uses_replication_count_not_evaluation_rows")),
    "TEST-030": ("one-to-one truth join and conflict rejection",
                 _n(MET, "test_truth_conflicts_rejected", "test_estimate_truth_conflicts_rejected",
                    "test_output_order_independent_of_input_and_truth_order")
                 + _n(DGP, "test_join_is_one_to_one_under_scrambled_rows_and_ids",
                      "test_join_rejects_unknown_or_malformed_ids", "test_invalid_truth_tables_are_rejected")),
    "TEST-031": ("table roundtrip and malformed rejection",
                 _n(T18, "test_saved_tables_roundtrip_exactly", "test_malformed_estimates_rejected",
                    "test_version_and_lineage_drift_rejected")
                 + _n(T16, "test_t16_float64_csv_roundtrip_is_bit_exact", "test_t16_malformed_cells_are_rejected")),
    "TEST-033": ("hash manifest, overwrite and mixed-run refusal",
                 _n(T18, "test_two_runs_hash_match_and_mixing_is_refused", "test_manifest_version_and_null_fields_rejected")
                 + _n(T16, "test_t16_two_runs_overwrite_and_merge_are_refused", "test_t16_post_write_tampering_is_detected")),
    "TEST-036": ("injected failures after earlier successes mark the run failed",
                 _n(T18, "test_zero_propensity_after_valid_replication_fails_closed",
                    "test_rank_deficient_train_fixture_late_in_plan_fails_closed",
                    "test_late_estimator_failure_discards_partial_replication",
                    "test_failed_replication_cannot_be_relabelled_or_omitted")),
    "TEST-045": ("static exclusion of rejected method families", [SCOPE]),
    "TEST-046": ("frozen configuration mutation rejection",
                 _n(PIPE, "test_every_frozen_value_mutation_is_rejected", "test_every_missing_key_is_rejected",
                    "test_unknown_key_rejected_in_every_object", "test_final_mode_rejects_other_replication_counts",
                    "test_smoke_can_never_claim_completion", "test_validate_config_detects_forced_tampering")),
}
STOCHASTIC: frozenset[str] = frozenset()


def run(command: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(command, cwd=kwargs.pop("cwd", ROOT), capture_output=True, text=True, **kwargs)


def pytest_entry(test_id: str, detail: str, nodes: list[str], tmp: str) -> dict:
    command = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--basetemp={tmp}/{test_id}", *nodes]
    done = run(command)
    tail = (done.stdout.strip().splitlines() or ["<no output>"])[-1]
    passed = re.search(r"(\d+) passed", tail)
    ok = done.returncode == 0 and passed and not re.search(r"skipped|failed|error|xfail|deselected", tail)
    shown = " ".join([".venv/bin/python", "-m", "pytest", "-q", *nodes])
    return {"test_id": test_id, "kind": "exact", "status": "pass" if ok else "fail", "command": shown,
            "exit_code": done.returncode, "detail": f"{detail}; result: {tail}"}


def clean_environment_smoke(tmp: str) -> dict:
    """TEST-047: fresh venv from requirements.lock, CLI smoke from outside the repository."""
    venv, out = f"{tmp}/clean-venv", f"{tmp}/clean-smoke"
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "VIRTUAL_ENV")}
    steps = [
        [PY, "-m", "venv", venv],
        [f"{venv}/bin/python", "-m", "pip", "install", "-q", "-r", str(ROOT / "requirements.lock")],
        [f"{venv}/bin/python", "-m", "pip", "check"],
        [f"{venv}/bin/python", "-m", "adaptivehealth.run", "--config", str(ROOT / "config/design_v1.json"),
         "--output-dir", out, "--seed", "8302026", "--smoke"],
    ]
    code, last = 0, ""
    for i, step in enumerate(steps):
        step_env = {**env, "PYTHONPATH": str(ROOT / "src")} if i == 3 else env
        done = run(step, cwd=tmp, env=step_env)
        code, last = done.returncode, (done.stdout.strip() or done.stderr.strip())[-400:]
        if code:
            break
    node = pytest_entry("TEST-047", "CLI smoke/no half-written output",
                        _n(T18, "test_cli_smoke_in_clean_directory", "test_interrupted_commit_leaves_no_partial_output"), tmp)
    ok = code == 0 and node["status"] == "pass" and Path(out, "run_manifest.json").is_file()
    return {"test_id": "TEST-047", "kind": "exact", "status": "pass" if ok else "fail",
            "command": "python -m venv; pip install -r requirements.lock; pip check; "
                       "python -m adaptivehealth.run ... --smoke; " + node["command"],
            "exit_code": code or node["exit_code"],
            "detail": f"fresh-venv smoke exit {code}, output: {last} | {node['detail']}; "
                      "final B=1000 counts are checked by TEST-032 in the core run itself"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    revision = run(["git", "rev-parse", "HEAD"], check=True).stdout.strip()
    if run(["git", "status", "--porcelain"], check=True).stdout.strip():
        print("error: working tree is dirty; evidence must describe a committed revision", file=sys.stderr)
        return 2
    out = Path(args.out)
    if out.exists():
        print(f"error: {out} exists", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        tests = [pytest_entry(tid, detail, nodes, tmp) for tid, (detail, nodes) in sorted(CHECKS.items())]
        tests.append(clean_environment_smoke(tmp))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"schema_version": "evidence_v1", "git_revision": revision, "tests": tests},
                              indent=2) + "\n", encoding="utf-8")
    failed = [t["test_id"] for t in tests if t["status"] != "pass"]
    print(f"wrote {out}: {len(tests)} entries; failed: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
