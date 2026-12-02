"""Phase-aware completeness of validation records; synthetic fixtures, not results."""
import copy
import pytest
from adaptivehealth.outputs import check_validation
from adaptivehealth.simulation import ExperimentIncompleteError

CORE = (*range(1, 34), 35, 36, 45, 46, 47, 48)
POST = (34, 37, 38, 39, 49)

def document():
    return {'schema_version':'output_v1', 'experiment_id':'v', 'status':'pass',
            'tests':[{'test_id':f'TEST-{i:03d}', 'kind':'exact', 'status':'pass'} for i in CORE]
                  + [{'test_id':f'TEST-{i:03d}', 'kind':'exact', 'status':'deferred'} for i in POST],
            'failing_run_keys':[], 'warnings':[], 'resolutions':[], 'optional_features':{}}

def test_core_requires_all_mandatory_ids_and_allows_only_post_core_deferral():
    d = document()
    check_validation(d, 'v', 'complete_core')
    for missing in (1, 34, 35, 38, 48, 49):
        bad = copy.deepcopy(d)
        bad['tests'] = [t for t in bad['tests'] if t['test_id'] != f'TEST-{missing:03d}']
        with pytest.raises(ExperimentIncompleteError):
            check_validation(bad, 'v', 'complete_core')
    bad = copy.deepcopy(d)
    bad['tests'][0]['status'] = 'deferred'
    with pytest.raises(ExperimentIncompleteError):
        check_validation(bad, 'v', 'complete_core')

def test_hard_failure_and_unresolved_or_exact_review_block_core():
    for status, kind, resolution in [('fail','exact',''), ('review','exact','claimed'),
                                     ('review','stochastic','')]:
        bad = document()
        bad['tests'][0].update(status=status, kind=kind, resolution=resolution)
        with pytest.raises(ExperimentIncompleteError):
            check_validation(bad, 'v', 'complete_core')
    d = document()
    d['tests'][0].update(status='review', kind='stochastic', resolution='investigated')
    check_validation(d, 'v', 'complete_core')
