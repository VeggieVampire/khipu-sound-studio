"""Strict export contract: no candidate values leak into eligible search runs."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import json,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'data/transcriptions/search_v1/E188';REPORT=ROOT/'reports/transcription/E188_search_v1'
def main():
    score=json.loads((ROOT/'data/transcriptions/E188_complete/events.json').read_text());original={e['event_id']:e for e in score['events']}
    data=json.loads((OUT/'events.json').read_text());ev=data['events'];index={e['event_id']:e for e in ev};runs=json.loads((OUT/'runs.json').read_text())
    assert len(index)==len(ev)==307
    assert data['metadata']['strict_only'] and not data['metadata']['decoding_rules_changed']
    for row in ev:
        e=original[row['event_id']];assert e['part']==row['part'] and e['measure']==row['measure']
        assert row['strict_written_pitch_eligible']==e['strict_pitch_eligible']
        assert row['strict_duration_eligible']==e['strict_rhythm_eligible']
        assert row['written_pitches']==(e['normalized']['pitches'] if row['strict_written_pitch_eligible'] else None)
        assert row['duration_quarters']==(e['primary_duration_quarters'] if row['strict_duration_eligible'] else None)
        if not row['strict_onset_eligible']:
            assert row['measure_offset_quarters'] is None and row['bar_grid_onset_quarters'] is None
        assert row['strict_timing_eligible']==(row['strict_duration_eligible'] and row['strict_onset_eligible'])
        assert row['strict_joint_monophonic_eligible']==(row['strict_written_pitch_eligible'] and row['strict_timing_eligible'] and row['kind']=='note')
        assert row['source_system']==(1 if row['measure']<=15 else 2 if row['measure']<=24 else 3)
        start=[1,16,25][row['source_system']-1]
        assert row['source_measure_order_in_system']==row['measure']-start+1
    flags=dict(pitch_direction='strict_written_pitch_eligible',relative_timing='strict_timing_eligible',joint_pitch_timing='strict_joint_monophonic_eligible')
    for policy,flag in flags.items():
        expected={r['event_id'] for r in ev if r[flag] and r['kind']!='rest' and (policy=='relative_timing' or r['kind']=='note')}
        actual=[]
        for run in [r for r in runs if r['policy']==policy]:
            members=[index[i] for i in run['event_ids']];actual.extend(run['event_ids']);assert len(members)==run['events']
            part=[r['event_id'] for r in ev if r['part']==run['part']]
            positions=[part.index(r['event_id']) for r in members]
            assert positions==list(range(positions[0],positions[0]+len(positions)))
            assert all(r['part']==run['part'] and r[flag] for r in members)
            if policy=='relative_timing':
                assert all(F(a['bar_grid_onset_quarters'])<F(b['bar_grid_onset_quarters']) for a,b in zip(members,members[1:]))
        assert set(actual)==expected and len(actual)==len(set(actual))
    for a in json.loads((OUT/'alternatives.json').read_text()):assert a['strict_use_permitted'] is False
    exclusions=json.loads((OUT/'exclusions.json').read_text())
    assert sum('primary_accidental_unresolved' in e['reasons'] for e in exclusions)==17
    assert sum('primary_tuplet_numeral_not_verified' in e['reasons'] for e in exclusions)==156
    for row in json.loads((OUT/'input_manifest.json').read_text()):
        raw=(ROOT/row['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256'] or ('sha256_lf_normalized' in row and hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()==row['sha256_lf_normalized'])
    coverage=json.loads((REPORT/'coverage.json').read_text())
    assert coverage['strict_pitch_noteheads']==302 and coverage['strict_duration_events']==151
    assert coverage['strict_joint_monophonic_events']==128
    result=dict(status='passed',schema=data['metadata']['schema'],events=307,run_records=len(runs),
        input_hashes_checked=len(json.loads((OUT/'input_manifest.json').read_text())),
        checks=['null unsupported values','no alternatives in strict runs','complete nonoverlapping eligible-event coverage','consecutive source events',
                'correct primary system/bar order','explicit accidental and duration exclusions','exact binary source hashes and exact-or-LF-canonical text hashes'],
        limitation='Source-supported single-transcriber reading; no independent expert adjudication or statistical significance assertion.')
    (REPORT/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
