"""T19 runner rejects malformed returned replications before persistence."""
import dataclasses
from pathlib import Path
import pytest
from adaptivehealth.config import load_config
from adaptivehealth.experiment import run_replication, _check_replication_identity
from adaptivehealth.simulation import ExperimentIncompleteError, ProvenanceError

CONFIG = Path(__file__).resolve().parents[1] / 'config/design_v1.json'

@pytest.fixture(scope='module')
def replication():
    cfg = load_config(CONFIG, mode='smoke')
    return cfg, run_replication(cfg, 'balanced', 500, 1, experiment_id='boundary')

@pytest.mark.parametrize('case', ['duplicate_cell', 'duplicate_model', 'estimate_split', 'fit_split', 'canonical_split'])
def test_runner_rejects_invalid_replication(replication, case):
    cfg, result = replication
    rows, fits = list(result.estimates), list(result.fit_diagnostics)
    if case == 'duplicate_cell': rows[-1] = rows[0]
    elif case == 'duplicate_model': fits[-1] = fits[0]
    elif case == 'estimate_split': rows[0] = dataclasses.replace(rows[0], evaluation_split_id=result.train_split_id)
    elif case == 'fit_split': fits[0] = dataclasses.replace(fits[0], fit_split_id=result.evaluation_split_id)
    elif case == 'canonical_split': result = dataclasses.replace(result, train_split_id='foreign')
    result = dataclasses.replace(result, estimates=tuple(rows), fit_diagnostics=tuple(fits))
    with pytest.raises((ExperimentIncompleteError, ProvenanceError)):
        _check_replication_identity(result, cfg, 'balanced', 500, 1, 'boundary', set())
