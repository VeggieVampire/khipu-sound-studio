"""Structural/source validation; not a substitute for independent musical review."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import json,hashlib
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
def main():
    score=json.loads((ROOT/'data/transcriptions/E188_complete/events.json').read_text())
    events=score['events'];coverage=score['measure_coverage'];bars=defaultdict(list)
    assert len({e['event_id'] for e in events})==len(events)==307
    assert len(coverage)==99 and len({(m['part'],m['measure']) for m in coverage})==99
    assert sum(m['source_state']=='blank_staff' for m in coverage)==16
    for e in events:
        bars[e['part'],e['measure']].append(e);n=e['normalized'];d=e['diplomatic']
        assert F(n['onset_quarters'])==2*(e['measure']-1)+F(n['measure_offset_quarters'])
        assert F(n['duration_quarters'])>0
        assert (e['kind']=='rest')==(len(n['pitches'])==0)
        assert (e['kind']=='chord')==(len(n['pitches'])>1)
        assert len(n['pitches'])==len(d['notes'])
        assert e['strict_rhythm_eligible']==(e['primary_duration_quarters'] is not None)
        if not e['strict_rhythm_eligible']:
            assert d['written']['tuplet']['continuation_interpretation']
        for nr,p in zip(d['notes'],n['pitches']):
            assert nr['normalized_pitch']==p and p in nr['primary_pitch_candidates']
            assert nr['strict_pitch_eligible']==(len(nr['primary_pitch_candidates'])==1)
        for kind in ['primary','edition']:
            im=Image.open(ROOT/e[kind+'_path']);x0,y0,x1,y1=e[kind+'_bbox']
            assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
    for (part,bar),ev in bars.items():
        assert sum(F(e['normalized']['duration_quarters']) for e in ev)==2,(part,bar)
        assert F(ev[0]['normalized']['measure_offset_quarters'])==0
        assert all(F(a['normalized']['onset_quarters'])+F(a['normalized']['duration_quarters'])==F(b['normalized']['onset_quarters']) for a,b in zip(ev,ev[1:]))
    assert not any(e['part']=='voice' and e['measure']<17 for e in events)
    assert sum(len(e['normalized']['pitches']) for e in events)==319
    assert sum(e['kind']=='chord' for e in events)==10
    assert sum(e['kind']=='rest' for e in events)==8
    old=json.loads((ROOT/'data/transcriptions/E188/events.json').read_text())['events']
    index={(e['part'],e['measure'],e['event_in_measure']):e for e in events}
    for e in old:
        a=index[e['part'],e['measure'],e['event_in_measure']]
        assert a['normalized']['pitches']==[e['pitch_normalized']]
        assert F(a['normalized']['duration_quarters'])==F(e['duration_quarters'])
    assert score['metadata']['repeats'][0]['start_measure'] is None
    assert score['metadata']['repeats'][0]['unfolded'] is False
    for row in json.loads((ROOT/'data/transcriptions/source_manifest.json').read_text()):
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
    result=dict(status='passed',work='E188',measures=33,part_measure_records=99,events=307,noteheads=319,
                source_hashes_checked=4,checkpoint_events_unchanged=52,independent_transcription_review=False,
                limitation='Validates structure, provenance and flagged-state consistency; does not adjudicate uncertain glyphs or candidate tuplets.')
    (ROOT/'reports/transcription/E188_complete/validation.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
