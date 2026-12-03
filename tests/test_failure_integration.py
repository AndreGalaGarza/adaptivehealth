"""Failure injection through the real replication boundary (TEST-022)."""
import logging
from pathlib import Path
from adaptivehealth import experiment, run
from adaptivehealth.outputs import read_run_outputs
from adaptivehealth.simulation import NumericalFitError

CONFIG = Path(__file__).resolve().parents[1] / 'config/design_v1.json'

def test_fit_failure_is_logged_and_saved_with_replication_context(tmp_path, monkeypatch, caplog):
    def fail_fit(train, model):
        raise NumericalFitError('injected rank deficiency', experiment_id=train.experiment_id,
                                scenario=train.logging_scenario, n=train.n,
                                b=train.replication_id, split_id=train.split_id)
    monkeypatch.setattr(experiment, 'fit_ols', fail_fit)
    with caplog.at_level(logging.ERROR):
        code = run.main(['--config', str(CONFIG), '--output-dir', str(tmp_path / 'injected'),
                         '--seed', '8302026', '--smoke'])
    assert code == 1
    saved = read_run_outputs(tmp_path / 'injected')
    assert saved['manifest']['run_status'] == 'failed'
    failure = saved['failures']['failures'][0]
    assert (failure['experiment_id'], failure['logging_scenario'], failure['n_train'], failure['replication_id']) == ('injected', 'balanced', 500, 1)
    assert failure['error_type'] == 'NumericalFitError'
    assert 'scenario=balanced n=500 b=1' in caplog.text
    assert not saved['estimates'] and saved['validation']['status'] == 'fail'
