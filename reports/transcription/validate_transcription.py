"""Validate owned source-linked transcription and exploratory checkpoint outputs."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import json,hashlib,itertools
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
def pitch(name):return 12*(int(name[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[name[0]]+(1 if '#' in name else 0)
def direction(v):return [(b>a)-(b<a) for a,b in zip(v,v[1:])]
def main():
    score=json.loads((ROOT/'data/transcriptions/E188/events.json').read_text());ev=score['events'];byid={e['event_id']:e for e in ev}
    assert len(byid)==len(ev)
    bars=defaultdict(list)
    for e in ev:
        bars[e['part'],e['measure']].append(e)
        assert e['pitch_midi']==pitch(e['pitch_normalized'])
        assert F(e['duration_quarters'])>0
        assert F(e['onset_quarters'])==F((e['measure']-1)*2)+F(e['measure_offset_quarters'])
        assert e['strict_pitch_eligible']==(len(e['primary_pitch_candidates'])==1)
        for source,box in [(e['primary_path'],e['primary_bbox']),(e['edition_path'],e['edition_bbox'])]:
            im=Image.open(ROOT/source);x0,y0,x1,y1=box;assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
    for (part,bar),events in bars.items():
        assert sum(F(e['duration_quarters']) for e in events)==2
        assert F(events[0]['measure_offset_quarters'])==0
        assert all(F(a['onset_quarters'])+F(a['duration_quarters'])==F(b['onset_quarters']) for a,b in zip(events,events[1:]))
    assert len(score['measures'])==24
    assert all(m['source_state']=='blank_staff' and m['explicit_rest'] is False for m in score['measures'] if m['part']=='voice')
    assert not any(e['part']=='voice' for e in ev)
    for row in json.loads((ROOT/'data/transcriptions/source_manifest.json').read_text()):
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
    seq={s['id']:s for s in json.loads((ROOT/'data/processed/sequences.json').read_text())}
    khipus=json.loads((ROOT/'data/processed/khipus.json').read_text());cords={(k['id'],c['id']):c for k in khipus for c in k['cords']}
    candidates=json.loads((ROOT/'reports/transcription/candidate_comparisons.json').read_text())
    for row in candidates:
        source=seq[row['sequence_id']];assert source['kind']=='individual_knot'
        assert all(e in source['event_ids'] for e in row['source_event_ids'])
        indices=[source['event_ids'].index(e) for e in row['source_event_ids']]
        assert [str(F(str(source['coordinates'][i]))) for i in indices]==row['physical_coordinates_cm']
        assert [source['tokens'][i] for i in indices]==row['source_tokens']
        gaps=[abs(F(str(source['coordinates'][b]))-F(str(source['coordinates'][a]))) for a,b in zip(indices,indices[1:])]
        if row['model'] in ['rhythm','spacing_interval_shape']:assert gaps==list(map(F,row['source_values']))
        else:
            lookup={k['raw']:k for k in cords[row['khipu'],row['cord']]['knots']};twists=[lookup[t]['twist'] for t in row['source_tokens']]
            assert all(t in ['S','Z'] for t in twists)
            predicted=[(a=='Z')-(b=='Z') for a,b in zip(twists,twists[1:])]
            if row['model']=='repeat_change':predicted=[int(x!=0) for x in predicted]
            assert list(map(F,predicted))==list(map(F,row['source_values']))
        music=[byid[i] for i in row['music_event_ids']];assert len(music)==row['events']
        assert music[0]['part']==row['part'] and [music[0]['measure'],music[-1]['measure']]==row['measures']
        if row['model']=='rhythm':
            y=[F(b['onset_quarters'])-F(a['onset_quarters']) for a,b in zip(music,music[1:])]
            assert y==list(map(F,row['target_values']))
        elif row['model'] in ['twist_direction','repeat_change','spacing_interval_shape']:
            alternatives=[tuple(pitch(p) for p in choice) for choice in itertools.product(*(e['primary_pitch_candidates'] for e in music))]
            values=[]
            for pp in alternatives:
                y=direction(pp)
                if row['model']=='repeat_change':y=[int(v!=0) for v in y]
                if row['model']=='spacing_interval_shape':y=[abs(b-a) for a,b in zip(pp,pp[1:])]
                values.append(y)
            assert all(v==values[0] for v in values)
            assert list(map(F,values[0]))==list(map(F,row['target_values']))
        mismatches=[i+1 for i,(a,b) in enumerate(zip(row['mapped_source_values'],row['target_values'])) if F(str(a))!=F(str(b))]
        assert mismatches==row['mismatching_value_indices']
        assert row['exact']==(len(mismatches)==0)
    result=dict(status='passed',work='E188',covered_measures=[1,8],full_piece_complete=False,note_events=len(ev),strict_pitch_events=sum(e['strict_pitch_eligible'] for e in ev),
                ambiguous_accidental_events=sum(not e['strict_pitch_eligible'] for e in ev),voice_measure_records=24,candidate_records=len(candidates),source_hashes=4)
    (ROOT/'reports/transcription/validation.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
