"""Check strict E191b eligibility, source adjacency, partial bars and input hashes."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'data/transcriptions/search_v1/E191b';REPORT=ROOT/'reports/transcription/E191b_search_v1'
def main():
    data=json.loads((OUT/'events.json').read_text());ev=data['events'];index={e['event_id']:e for e in ev}
    original={e['event_id']:e for e in json.loads((ROOT/'data/transcriptions/E191b/events.json').read_text())['events']}
    assert len(ev)==len(index)==233 and data['metadata']['partial_bars']==[13,14]
    for r in ev:
        e=original[r['event_id']];ornament=r['part'] in ['violin','voice'] and r['measure'] in [11,16]
        assert r['strict_written_pitch_eligible']==(e['strict_pitch_eligible'] and not ornament)
        assert r['strict_duration_eligible']==(e['strict_rhythm_eligible'] and not ornament)
        assert r['written_pitches']==(e['normalized']['pitches'] if r['strict_written_pitch_eligible'] else None)
        assert r['duration_quarters']==(e['primary_duration_quarters'] if r['strict_duration_eligible'] else None)
        if not r['strict_onset_eligible']:assert r['bar_grid_onset_quarters'] is None and r['measure_offset_quarters'] is None
        assert r['strict_timing_eligible']==(r['strict_onset_eligible'] and r['strict_duration_eligible'])
        assert r['strict_joint_monophonic_eligible']==(r['strict_written_pitch_eligible'] and r['strict_timing_eligible'] and r['kind']=='note')
        if r['part']=='voice':assert r['written_pitches'] is None
        assert r['source_system']==e['source_system'] and r['source_measure_order_in_system']==e['source_measure_order_in_system']
    policies=dict(pitch_direction='strict_written_pitch_eligible',relative_timing='strict_timing_eligible',joint_pitch_timing='strict_joint_monophonic_eligible')
    runs=json.loads((OUT/'runs.json').read_text())
    for policy,flag in policies.items():
        actual=[];expected={r['event_id'] for r in ev if r[flag] and r['kind']=='note'}
        for run in [r for r in runs if r['policy']==policy]:
            members=[index[i] for i in run['event_ids']];actual.extend(run['event_ids']);assert len(members)==run['events']
            part=[e['event_id'] for e in ev if e['part']==run['part']];positions=[part.index(e['event_id']) for e in members]
            assert positions==list(range(positions[0],positions[0]+len(positions)))
            assert not(members[0]['measure']<=13<members[-1]['measure'])
            assert all(e[flag] for e in members)
            if policy!='pitch_direction':assert all(F(a['bar_grid_onset_quarters'])<F(b['bar_grid_onset_quarters']) for a,b in zip(members,members[1:]))
        assert set(actual)==expected and len(actual)==len(set(actual))
    manifest=json.loads((OUT/'input_manifest.json').read_text())
    for r in manifest:
        raw=(ROOT/r['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r['sha256'] or ('sha256_lf_normalized' in r and hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()==r['sha256_lf_normalized'])
    assert all(not a['strict_use_permitted'] for a in json.loads((OUT/'alternatives.json').read_text()))
    cov=json.loads((REPORT/'coverage.json').read_text());assert cov['strict_joint_monophonic_events']==173
    result=dict(status='passed',schema=data['metadata']['schema'],events=233,run_records=len(runs),input_hashes_checked=len(manifest),
        checks=['null exclusions','no vocal pitches/graces in strict pitch runs','source contiguity','repeat boundary breaks','partial-bar positions','exact binary/LF-canonical text hashes'],
        limitation='Single-transcriber primary-aligned reading; no independent adjudication or significance claim.')
    (REPORT/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
