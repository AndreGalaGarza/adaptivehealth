"""Reconstructed T15/T16 tests from preserved bytecode and acceptance criteria.

This is a readable reconstruction, not the original source. No bytecode is loaded.
"""
import dataclasses
import errno
import hashlib
import inspect
import json
import re
from pathlib import Path

import numpy as np
import pytest
from adaptivehealth import outputs
from adaptivehealth.config import load_config, POLICY_IDS, ESTIMATOR_IDS, ConfigError
from adaptivehealth.experiment import run_replication, validate_estimate_rows, record_failure
from adaptivehealth.estimators import fit_ols, build_design
from adaptivehealth.policies import policy_actions
from adaptivehealth.simulation import (simulate_batch, SchemaError, ProvenanceError,
    ExperimentIncompleteError, OutputCollisionError)

CONFIG = Path(__file__).resolve().parents[1] / 'config/design_v1.json'
GIT = {'revision': 'unavailable', 'dirty': 'unavailable'}
ENV = {'python':'t', 'platform':'t', 'packages':{'numpy':'t'}, 'blas':'unavailable'}
TIME = '2026-12-01T00:00:00Z'

def validation(eid, status='incomplete', failing=()):
    return {'schema_version':'output_v1','experiment_id':eid,'status':status,'tests':[],
            'failing_run_keys':list(failing),'warnings':[],'resolutions':[],
            'optional_features':{'level2':'not_run','level3':'not_run'}}

def fixture_run(eid='t16-a', mode='smoke', sizes=(500,1000,2000)):
    cfg = load_config(CONFIG, mode=mode)
    slices = [run_replication(cfg,'balanced',n,1,experiment_id=eid) for n in sizes]
    return outputs.RunOutput(config=cfg, experiment_id=eid,
        run_status='smoke_only' if mode == 'smoke' else 'failed',
        validation=validation(eid, 'incomplete' if mode == 'smoke' else 'fail',
                              () if mode == 'smoke' else ('balanced:500:2',)),
        estimates=tuple(x for sl in slices for x in sl.estimates),
        fit_diagnostics=tuple(x for sl in slices for x in sl.fit_diagnostics))

def write(tmp, obj):
    return outputs.write_run_outputs(obj, tmp / obj.experiment_id, git_state=GIT, environment=ENV, created_utc=TIME)

def test_t15_replication_rows_and_independent_estimates():
    cfg=load_config(CONFIG,mode='final'); eid='t15-test'
    result=run_replication(cfg,'balanced',500,1,experiment_id=eid)
    train=simulate_batch(cfg,'balanced',500,1,'train',experiment_id=eid)
    ev=simulate_batch(cfg,'balanced',500,1,'eval',experiment_id=eid)
    fits={m:fit_ols(train,m) for m in ('full','reduced')}
    assert result.train_split_id != result.evaluation_split_id
    assert len(result.estimates)==9 and len(result.fit_diagnostics)==2
    assert {(r.policy,r.estimator) for r in result.estimates} == {(p,e) for p in POLICY_IDS for e in ESTIMATOR_IDS}
    assert {r.evaluation_split_id for r in result.estimates} == {result.evaluation_split_id}
    for row in result.estimates:
        action=policy_actions(row.policy,ev.context); match=ev.A == action
        if row.estimator=='ipw': expected=np.mean(match*ev.R/ev.e_logged)
        else:
            model=fits[row.estimator.removeprefix('dr_')]
            target=build_design(ev.context,action,model.model_type) @ model.coefficients
            observed=build_design(ev.context,ev.A,model.model_type) @ model.coefficients
            expected=np.mean(target+match*(ev.R-observed)/ev.e_logged)
        assert row.estimate == pytest.approx(expected,abs=1e-12)
        assert row.true_value == {'never':16.,'always':19.,'available':19.5}[row.policy]
        assert row.error == row.estimate-row.true_value

def test_t15_actual_output_exclusions():
    rows=run_replication(load_config(CONFIG,mode='final'),'balanced',500,1,experiment_id='t15-test').estimates
    validate_estimate_rows(rows[::-1])
    with pytest.raises(SchemaError): validate_estimate_rows((dataclasses.replace(rows[0],estimator='oracle'),*rows[1:]))
    with pytest.raises(ExperimentIncompleteError): validate_estimate_rows(rows+(rows[0],))
    with pytest.raises(ExperimentIncompleteError): validate_estimate_rows(rows[:-1])
    with pytest.raises(SchemaError): validate_estimate_rows((dataclasses.replace(rows[0],true_value=-1.),*rows[1:]))

def test_t16_concurrent_empty_directory_is_never_replaced(tmp_path,monkeypatch):
    obj=fixture_run(); orig=outputs._rename_noreplace
    def race(src,dst): dst.mkdir(); orig(src,dst)
    monkeypatch.setattr(outputs,'_rename_noreplace',race)
    with pytest.raises(OutputCollisionError): write(tmp_path,obj)
    assert (tmp_path/obj.experiment_id).is_dir() and list((tmp_path/obj.experiment_id).iterdir())==[]
    assert list(tmp_path.iterdir()) == [tmp_path/obj.experiment_id]

def test_t16_rename_noreplace_refuses_existing_targets(tmp_path):
    for kind in ('empty_dir','file'):
        src=tmp_path/('src-'+kind); src.mkdir(); (src/'x').write_text('keep')
        dst=tmp_path/('dst-'+kind)
        if kind=='empty_dir': dst.mkdir()
        else: dst.write_text('keep')
        with pytest.raises(OSError): outputs._rename_noreplace(src,dst)
        assert (src/'x').read_text()=='keep'
        assert list(dst.iterdir())==[] if kind=='empty_dir' else dst.read_text()=='keep'
    outputs._rename_noreplace(tmp_path/'src-file',tmp_path/'free')
    assert (tmp_path/'free'/'x').read_text()=='keep' and not (tmp_path/'src-file').exists()

def test_t16_unsupported_atomic_rename_fails_closed(tmp_path,monkeypatch):
    def unsupported(*args): raise OSError(errno.ENOSYS,'unsupported')
    monkeypatch.setattr(outputs,'_rename_noreplace',unsupported)
    with pytest.raises(OutputCollisionError): write(tmp_path,fixture_run())
    assert list(tmp_path.iterdir())==[]

def test_t16_roundtrip_hashes_order_and_manifest(tmp_path):
    obj=fixture_run(); obj=dataclasses.replace(obj,estimates=obj.estimates[::-1],fit_diagnostics=obj.fit_diagnostics[::-1])
    manifest=write(tmp_path,obj); root=tmp_path/obj.experiment_id; data=outputs.read_run_outputs(root)
    assert [r['true_value'] for r in data['truths']]==[16.,19.,19.5]
    assert [r['policy'] for r in data['truths']]==list(POLICY_IDS)
    assert len(data['estimates'])==27 and len(data['fit_diagnostics'])==6
    assert manifest==data['manifest'] and manifest['run_status']=='smoke_only' and manifest['mode']=='smoke'
    assert manifest['config_sha256']==obj.config.config_sha256 and manifest['run_identity_sha256']==obj.config.run_identity_sha256
    assert json.loads((root/'config_resolved.json').read_text())==obj.config.to_dict()
    for name, meta in manifest['files'].items():
        raw=(root/name).read_bytes(); assert hashlib.sha256(raw).hexdigest()==meta['sha256'] and len(raw)==meta['bytes']
    other=tmp_path/'other'; other.mkdir(); write(other,obj)
    assert all((root/p.relative_to(other/obj.experiment_id)).read_bytes()==p.read_bytes() for p in (other/obj.experiment_id).rglob('*') if p.is_file())

def test_t16_float64_csv_roundtrip_is_bit_exact():
    rows=[dataclasses.asdict(r) for r in fixture_run().estimates[:9]]
    vals=[float(np.nextafter(19.,20.)),0.30000000000000004,1e-300,-0.0,5e-324,1.7976931348623157e308,16.000000000000004,123456789.12345679,1e16]
    for row,value in zip(rows,vals): row['estimate']=value
    back=outputs.decode_csv('estimates',outputs.encode_csv('estimates',rows))
    orig={(r['policy'],r['estimator']):r['estimate'] for r in rows}
    for row in back: assert row['estimate'].hex()==orig[row['policy'],row['estimator']].hex()

@pytest.mark.parametrize('line,column,new',[(1,10,'nan'),(1,10,'NaN'),(1,10,'inf'),(1,10,''),(1,3,'500.0'),(1,9,'oracle'),(1,2,'other'),(1,11,'16.00'),(1,13,'x')],ids=['nan','NaN','inf','empty','int-as-float','bad-estimator','bad-scenario','noncanonical-float','bad-float'])
def test_t16_malformed_cells_are_rejected(line,column,new):
    good=outputs.encode_csv('estimates',[dataclasses.asdict(r) for r in fixture_run().estimates])
    assert outputs.decode_csv('estimates',good)
    lines=good.decode().split('\n'); cells=lines[line].split(','); cells[column]=new; lines[line]=','.join(cells)
    with pytest.raises(SchemaError): outputs.decode_csv('estimates','\n'.join(lines).encode())

def test_t16_malformed_structure_is_rejected():
    raw=outputs.encode_csv('estimates',[dataclasses.asdict(r) for r in fixture_run().estimates]).decode(); lines=raw.splitlines(); head=lines[0].split(',')
    bad=[','.join(head[:-1])+'\n'+'\n'.join(lines[1:])+'\n',lines[0]+',extra\n'+'\n'.join(lines[1:])+'\n',lines[0].replace('experiment_id','exp_id')+'\n'+'\n'.join(lines[1:])+'\n',lines[0]+'\n'+lines[1].rsplit(',',1)[0]+'\n',raw+lines[1]+'\n',lines[0]+'\n'+'\n'.join(reversed(lines[1:]))+'\n','',raw.replace('\n','\r\n')]
    # Alphabetical sorting by policy differs from the required enum ordering.
    alphabetic=sorted(lines[1:], key=lambda line: (int(line.split(',')[3]), line.split(',')[7], line.split(',')[9]))
    bad.append(lines[0]+'\n'+'\n'.join(alphabetic)+'\n')
    for item in bad:
        with pytest.raises(SchemaError): outputs.decode_csv('estimates',item.encode())

def mutate(obj,which):
    rows=list(obj.estimates); fits=list(obj.fit_diagnostics); r=rows[0]; f=fits[0]
    if which=='design': rows[0]=dataclasses.replace(r,design_version='design_v2')
    elif which=='mixed': rows[0]=dataclasses.replace(r,experiment_id='t16-other')
    elif which=='truth': rows[0]=dataclasses.replace(r,true_value=16.5,error=r.estimate-16.5,squared_error=(r.estimate-16.5)**2)
    elif which=='nan': rows[0]=dataclasses.replace(r,estimate=float('nan'))
    elif which=='duplicate': rows.append(rows[0])
    elif which=='split': rows[0]=dataclasses.replace(r,evaluation_split_id='design_v1:balanced:n0500:b0001:train')
    elif which=='missing': rows.pop()
    elif which=='unequal': rows[0]=dataclasses.replace(r,n_eval=1000)
    elif which=='fit_lineage': fits[0]=dataclasses.replace(f,fit_split_id=f.evaluation_split_id)
    elif which=='model': fits[0]=dataclasses.replace(f,model_version='ols_v0')
    return dataclasses.replace(obj,estimates=tuple(rows),fit_diagnostics=tuple(fits))

@pytest.mark.parametrize('which,error',[('design',SchemaError),('mixed',ProvenanceError),('truth',SchemaError),('nan',SchemaError),('duplicate',SchemaError),('split',ProvenanceError),('missing',ExperimentIncompleteError),('unequal',SchemaError),('fit_lineage',ProvenanceError),('model',SchemaError)])
def test_t16_invalid_run_content_is_rejected_and_leaves_nothing(tmp_path,which,error):
    with pytest.raises(error): write(tmp_path,mutate(fixture_run(),which))
    assert list(tmp_path.iterdir())==[]

def test_t16_two_runs_overwrite_and_merge_are_refused(tmp_path):
    a=fixture_run('t16-a'); b=fixture_run('t16-b'); write(tmp_path,a); write(tmp_path,b)
    before={str(p.relative_to(tmp_path/'t16-a')):p.read_bytes() for p in (tmp_path/'t16-a').rglob('*') if p.is_file()}
    with pytest.raises(OutputCollisionError): write(tmp_path,a)
    assert before=={str(p.relative_to(tmp_path/'t16-a')):p.read_bytes() for p in (tmp_path/'t16-a').rglob('*') if p.is_file()}
    (tmp_path/'t16-c').mkdir()
    with pytest.raises(OutputCollisionError): write(tmp_path,dataclasses.replace(a,experiment_id='t16-c'))
    with pytest.raises(ProvenanceError): write(tmp_path,dataclasses.replace(a,experiment_id='elsewhere'))
    with pytest.raises(SchemaError): write(tmp_path,dataclasses.replace(a,experiment_id='../x'))
    root=tmp_path/'t16-a'; payload=(tmp_path/'t16-b'/'estimates.csv').read_bytes(); (root/'estimates.csv').write_bytes(payload)
    manifest=json.loads((root/'run_manifest.json').read_text()); manifest['files']['estimates.csv']={'sha256':hashlib.sha256(payload).hexdigest(),'bytes':len(payload)}
    (root/'run_manifest.json').write_bytes(outputs.canonical_json(manifest))
    with pytest.raises(ProvenanceError): outputs.read_run_outputs(root)

@pytest.mark.parametrize('name',['append-byte','stray-file','missing-file','manifest-version','manifest-null','manifest-id','manifest-status','config-fingerprint'])
def test_t16_post_write_tampering_is_detected(tmp_path,name):
    obj=fixture_run(); write(tmp_path,obj); root=tmp_path/obj.experiment_id
    if name=='append-byte':
        p=root/'estimates.csv'; p.write_bytes(p.read_bytes()+b'x')
    elif name=='stray-file': (root/'stray').write_text('x')
    elif name=='missing-file': (root/'estimates.csv').unlink()
    else:
        p=root/'run_manifest.json'; m=json.loads(p.read_text())
        if name=='config-fingerprint':
            cfg_path=root/'config_resolved.json'; cfg=json.loads(cfg_path.read_text()); cfg['base_seed']+=1
            payload=outputs.canonical_json(cfg); cfg_path.write_bytes(payload)
            m['files']['config_resolved.json']={'sha256':hashlib.sha256(payload).hexdigest(),'bytes':len(payload)}
        if name=='manifest-version': m['schema_version']='output_v0'
        elif name=='manifest-null': m['created_utc']=None
        elif name=='manifest-id': m['experiment_id']='other'
        elif name=='manifest-status': m['run_status']='complete_core'
        p.write_bytes(outputs.canonical_json(m))
    errors={'append-byte':ProvenanceError,'stray-file':ProvenanceError,'missing-file':ProvenanceError,
            'manifest-version':SchemaError,'manifest-null':SchemaError,'manifest-id':ProvenanceError,
            'manifest-status':ExperimentIncompleteError,'config-fingerprint':ProvenanceError}
    with pytest.raises(errors[name]):
        outputs.read_run_outputs(root,expected_experiment_id=obj.experiment_id)

def test_t16_status_honesty(tmp_path):
    smoke=fixture_run()
    with pytest.raises(ConfigError): write(tmp_path,dataclasses.replace(smoke,run_status='complete_core'))
    final=fixture_run('t16-f',mode='final',sizes=(500,))
    doc=validation('t16-f','pass'); doc['tests']=[{'test_id':'TEST-031','kind':'exact','status':'pass'}]
    with pytest.raises(ExperimentIncompleteError): write(tmp_path,dataclasses.replace(final,run_status='complete_core',validation=doc))
    with pytest.raises(ExperimentIncompleteError): outputs.check_validation(validation('t','incomplete'),'t','complete_core')
    deferred=validation('t','pass'); deferred['tests']=[{'test_id':'TEST-031','kind':'exact','status':'deferred'}]
    with pytest.raises(ExperimentIncompleteError): outputs.check_validation(deferred,'t','complete_core')
    failure=record_failure(SchemaError('injected'),final.config,experiment_id='t16-f',scenario='balanced',n=500,replication_id=2)
    final=dataclasses.replace(final,failures=(failure,))
    manifest=write(tmp_path,final); loaded=outputs.read_run_outputs(tmp_path/'t16-f')
    assert manifest['run_status']=='failed' and loaded['validation']['status']=='fail'
    assert manifest['counts']['estimates']==9 and manifest['counts']['estimates_expected']==27000 and manifest['counts']['fit_diagnostics_expected']==6000
    assert [r['true_value'] for r in loaded['truths']]==[16.,19.,19.5]

def test_t16_module_has_no_seed_or_scope_violations():
    source=inspect.getsource(outputs)
    assert not re.search(r'default_rng|import random|time\.time|(?<![\w.])hash\(',source)
    assert 'clip' not in source.lower() and 'propensity' not in source.lower()
