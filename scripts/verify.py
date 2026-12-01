"""Independent consistency checks across preserved sources, results and audio."""
from pathlib import Path
import hashlib,json,subprocess,sys,wave
import numpy as np
import mido
ROOT=Path(__file__).resolve().parents[1]

def read(p):return json.loads((ROOT/p).read_text(encoding='utf8'),parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))
def main():
    inventory=read('data/raw_inventory.json')
    for source in inventory:assert hashlib.sha256((ROOT/source['path']).read_bytes()).hexdigest()==source['sha256'],source['path']
    rows=read('reports/matches.json');sequences={s['id']:s for s in read('data/processed/sequences.json')};music=read('data/processed/music.json')
    for r in rows:
        n=r['event_count'];assert len(r['physical_coordinates_cm'])==n==len(r['music_events'])
        physical=np.array(r['physical_coordinates_cm']);gaps=np.abs(np.diff(physical))
        np.testing.assert_allclose(gaps,r['physical_gaps_cm']);assert (gaps>0).all()
        source=sequences[r['sequence_id']];np.testing.assert_allclose(physical,[source['coordinates'][i] for i in r['coordinate_indices']])
        actual=np.diff([e['onset_beats'] for e in r['music_events']]);np.testing.assert_allclose(actual,r['music_ioi_beats'])
        a=gaps/np.exp(np.log(gaps).mean());b=actual/np.exp(np.log(actual).mean())
        np.testing.assert_allclose(a,r['khipu_ratios']);np.testing.assert_allclose(b,r['music_ratios'])
        assert abs(float(np.sqrt(np.mean((np.log(a)-np.log(b))**2)))-r['rms_log_distance'])<1e-9
        assert 0<=r['p_gap_order']<=r['p_holm_gap_order']<=1
        assert r['measure_start']==r['music_events'][0]['measure']
    for part in music:
        expected=80 if part['song']=='Hanacpachap cussicuinin' else 14
        assert abs(sum(e['duration_beats'] for e in part['events'])+sum(e['duration_beats'] for e in part['rests'])-expected)<1e-9,part['id']
    audio=read('audio/manifest.json')
    for item in audio:
        midi=mido.MidiFile(ROOT/item['midi']);count=sum(m.type=='note_on' and m.velocity>0 for t in midi.tracks for m in t)
        assert count==len(item['events'])
        with wave.open(str(ROOT/item['wav'])) as f:
            assert f.getframerate()==22050 and f.getnchannels()==1 and f.getnframes()>0
            assert np.any(np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')!=0)
    result=dict(raw_files_verified=len(inventory),match_records_verified=len(rows),music_parts_verified=len(music),audio_pairs_verified=len(audio),status='passed')
    (ROOT/'reports/verification.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
