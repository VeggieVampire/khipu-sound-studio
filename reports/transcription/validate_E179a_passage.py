"""Validate passage contract and every retained five-candidate comparison."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,math
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data/transcriptions/search_v1/E179a_passage01';OUT=ROOT/'reports/transcription/E179a_passage01'
def main():
    for p in DATA.iterdir():
        if p.suffix in ['.json','.csv']:assert b'\r\n' not in p.read_bytes(),p
    score=json.loads((DATA/'events.json').read_text());ev=score['events'];index={e['event_id']:e for e in ev};notes=ev[:5]
    assert len(ev)==len(index)==6 and [e['kind'] for e in ev]==['note']*5+['rest']
    assert sum(F(e['duration_quarters']) for e in ev if e['measure']==2)==4
    assert all(F(a['bar_grid_onset_quarters'])+F(a['duration_quarters'])==F(b['bar_grid_onset_quarters']) for a,b in zip(ev,ev[1:]))
    assert all(e['strict_joint_monophonic_eligible'] for e in notes)
    assert ev[-1]['duration_quarters'] is None and not ev[-1]['strict_timing_eligible'] and ev[-1]['written_pitches'] is None
    assert not score['metadata']['full_score_complete'] and not score['metadata']['repeat_unfolded']
    for e in ev:
        im=Image.open(ROOT/e['source_path']);x0,y0,x1,y1=e['source_bbox'];assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
        assert not e['diplomatic']['tie_start'] and not e['diplomatic']['tie_stop']
    for e in notes:
        p=e['written_pitches'][0];idx=12*(int(p[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[p[0]]+int('#' in p)
        assert [idx]==e['written_pitch_indices']
    runs=json.loads((DATA/'runs.json').read_text());assert len(runs)==3
    assert all(r['event_ids']==[e['event_id'] for e in notes] for r in runs)
    for r in json.loads((DATA/'input_manifest.json').read_text()):
        raw=(ROOT/r['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r['sha256'] or ('sha256_lf_normalized' in r and hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()==r['sha256_lf_normalized'])
    seq={s['id']:s for s in json.loads((ROOT/'data/processed/sequences.json').read_text())};kp=json.loads((ROOT/'data/processed/khipus.json').read_text());cords={(k['id'],c['id']):c for k in kp for c in k['cords']}
    candidates=json.loads((OUT/'best_five.json').read_text());assert len(candidates)==len({(r['khipu'],r['cord']) for r in candidates})==5
    target=[0,1,1,-1];tg=[F('3/2'),F('1/2'),F(1),F(1)]
    for r in candidates:
        s=seq[r['sequence_id']];ii=[s['event_ids'].index(i) for i in r['source_event_ids']]
        assert [s['tokens'][i] for i in ii]==r['source_tokens']
        coords=[F(str(s['coordinates'][i])) for i in ii];assert coords==list(map(F,r['physical_coordinates_cm']))
        gaps=[abs(b-a) for a,b in zip(coords,coords[1:])];assert gaps==list(map(F,r['physical_gaps_cm']))
        lookup={k['raw']:k for k in cords[r['khipu'],r['cord']]['knots']};tw=[lookup[t]['twist'] for t in r['source_tokens']]
        td=[(a=='Z')-(b=='Z') for a,b in zip(tw,tw[1:])];assert td==r['predicted_direction'] and target==r['target_direction']
        assert [i+1 for i,(a,b) in enumerate(zip(td,target)) if a!=b]==r['direction_mismatching_transition_indices']
        assert r['direction_hits']==4-len(r['direction_mismatching_transition_indices'])
        mapped=[v*F(r['global_scale']) for v in gaps];assert mapped==list(map(F,r['mapped_gaps_quarters']))
        assert [i+1 for i,(a,b) in enumerate(zip(mapped,tg)) if a!=b]==r['timing_mismatching_transition_indices']
        a=[math.log(float(v)) for v in gaps];b=[math.log(float(v)) for v in tg];ma=sum(a)/4;mb=sum(b)/4
        error=math.sqrt(sum(((x-ma)-(y-mb))**2 for x,y in zip(a,b))/4);assert abs(error-r['timing_shape_error'])<1e-12
        assert r['music_event_ids']==[e['event_id'] for e in notes] and not r['exact_joint']
    summary=json.loads((OUT/'comparison_summary.json').read_text());outcomes=json.loads((OUT/'all_eligible_cord_outcomes.json').read_text())
    assert len(outcomes)==summary['physical_eligible_cords']==114
    assert sum(r['physical_windows'] for r in outcomes)==summary['physical_windows_including_both_orientations']==344
    assert sum(r['twist_eligible_windows'] for r in outcomes)==summary['twist_eligible_windows']==256
    assert summary['exact_joint_windows']==summary['exact_direction_windows']==summary['exact_timing_windows']==0
    result=dict(status='passed',schema=score['metadata']['schema'],strict_note_events=5,unresolved_terminal_rests=1,candidates_checked=5,
        source_hashes_checked=6,physical_windows=344,twist_windows=256,
        checks=['source bounds/hashes','written bar2 sum and consecutive offsets','pitch index spelling','null unresolved rest duration','no ties fabricated',
                'run membership','exact physical coordinates and raw knot twists','fixed transition rule','global scaling/mismatches','search denominators'],
        limitation='Structural and provenance checks; not an independent second-transcriber adjudication or statistical significance test.')
    (OUT/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
