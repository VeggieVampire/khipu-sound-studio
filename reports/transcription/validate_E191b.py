"""Validate E191b and exact comparison arithmetic without resolving uncertain readings."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import json,hashlib,itertools
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
def pitch(p):return 12*(int(p[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[p[0]]+int('#' in p)
def main():
    score=json.loads((ROOT/'data/transcriptions/E191b/events.json').read_text());ev=score['events'];coverage=score['measure_coverage'];bars=defaultdict(list)
    assert len(ev)==233 and len({e['event_id'] for e in ev})==233
    assert len(coverage)==78 and len({(m['part'],m['measure']) for m in coverage})==78
    assert sum(m['source_state']=='blank_staff' for m in coverage)==16
    for e in ev:
        bars[e['part'],e['measure']].append(e);n=e['normalized'];d=e['diplomatic']
        assert F(n['duration_quarters'])>0
        assert len(n['pitches'])==int(e['kind']=='note')
        assert n['pitches_midi']==[pitch(p) for p in n['pitches']]
        assert d['explicit_rest']==(e['kind']=='rest')
        if e['part']=='voice':assert not e['strict_pitch_eligible']
        for kind in ['primary','edition']:
            im=Image.open(ROOT/e[kind+'_path']);x0,y0,x1,y1=e[kind+'_bbox']
            assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
    for (part,bar),events in bars.items():
        length=1 if bar in [13,14] else 2
        assert sum(F(e['normalized']['duration_quarters']) for e in events)==length
        assert F(events[0]['normalized']['measure_offset_quarters'])==0
        assert all(F(a['normalized']['onset_quarters'])+F(a['normalized']['duration_quarters'])==F(b['normalized']['onset_quarters']) for a,b in zip(events,events[1:]))
    assert len(score['grace_notes'])==4
    assert all(g['normalized_duration_quarters'] is None and not g['strict_comparison_eligible'] for g in score['grace_notes'])
    assert all(r.get('unfolded',False) is False for r in score['metadata']['repeats'])
    for row in json.loads((ROOT/'data/transcriptions/source_manifest.json').read_text()):
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
    seq={s['id']:s for s in json.loads((ROOT/'data/processed/sequences.json').read_text())}
    kp=json.loads((ROOT/'data/processed/khipus.json').read_text());cords={(k['id'],c['id']):c for k in kp for c in k['cords']}
    targets={}
    for folder in ['E188_complete','E191b']:
        targets.update({e['event_id']:e for e in json.loads((ROOT/f'data/transcriptions/{folder}/events.json').read_text())['events']})
    candidates=json.loads((ROOT/'reports/transcription/tupamaro_comparisons/candidates.json').read_text())
    for r in candidates:
        source=seq[r['sequence_id']];ii=[source['event_ids'].index(i) for i in r['source_event_ids']]
        assert [source['tokens'][i] for i in ii]==r['source_tokens']
        coords=[F(str(source['coordinates'][i])) for i in ii]
        assert coords==list(map(F,r['physical_coordinates_cm']))
        gaps=[abs(b-a) for a,b in zip(coords,coords[1:])]
        lookup={k['raw']:k for k in cords[r['khipu'],r['cord']]['knots']};tw=[lookup[t]['twist'] for t in r['source_tokens']]
        assert tw==r['source_twists']
        music=[targets[i] for i in r['music_event_ids']];assert len(music)==r['events']
        assert all(e['kind']=='note' and e['part']==r['part'] for e in music)
        assert [music[0]['measure'],music[-1]['measure']]==r['measures']
        pp=[e['diplomatic']['notes'][0]['primary_pitch_candidates'] for e in music]
        if r['model']=='rhythm':
            assert all(e['strict_rhythm_eligible'] for e in music)
            x=gaps;y=[F(b['normalized']['onset_quarters'])-F(a['normalized']['onset_quarters']) for a,b in zip(music,music[1:])]
        else:
            variants=[]
            for notes in itertools.product(*pp):
                ints=[pitch(b)-pitch(a) for a,b in zip(notes,notes[1:])]
                variants.append([abs(i) if r['model']=='spacing_interval_shape' else (int(i!=0) if r['model']=='repeat_change' else (i>0)-(i<0)) for i in ints])
            assert all(v==variants[0] for v in variants);y=variants[0]
            x=gaps if r['model']=='spacing_interval_shape' else [(a=='Z')-(b=='Z') for a,b in zip(tw,tw[1:])]
            if r['model']=='repeat_change':x=[int(v!=0) for v in x]
        assert list(map(F,r['source_values']))==list(map(F,x)) and list(map(F,r['target_values']))==list(map(F,y))
        assert [F(a)*F(r['global_scale']) for a in x]==list(map(F,y))
        assert r['mismatching_value_indices']==[]
    summary=json.loads((ROOT/'reports/transcription/tupamaro_comparisons/summary.json').read_text())
    for model,c in summary['models'].items():assert c['eligible_cords']==c['eligible_cords_without_exact_match']+c['cords_with_any_exact_match']
    result=dict(status='passed',work='E191b',measures=26,partial_measures=[13,14],events=233,noteheads=223,grace_notes=4,
                source_hashes_checked=4,comparison_candidates_checked=len(candidates),limitation='Structural/source and arithmetic checks; uncertain glyphs, vocal clef and performance practice need independent review.')
    (ROOT/'reports/transcription/E191b/validation.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
