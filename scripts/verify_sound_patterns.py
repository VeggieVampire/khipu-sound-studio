"""Verify the interim sound search, original source bytes, and every new audio event."""
import hashlib,json,wave
from pathlib import Path
import numpy as np
import mido
from search_sound_patterns import ROOT,OUT,load,canonical_gaps
from artifacts import color_code,PROGRAMS

def main():
    inputs=load('reports/sound_patterns/input_manifest.json')
    for r in inputs:assert hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['sha256'],r['path']
    archived=load('data/source_manifest_codex_v2.json')
    for r in archived['records']:assert hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['sha256']
    registry=load('data/processed/codex_sources_v2.json');assert len(registry)==20
    assert len({r['primary_manuscript']['path'] for r in registry})==18
    assert not any(r['complete_transcription'] for r in registry)
    rows=load('reports/sound_patterns/matches.json');summary=load('reports/sound_patterns/summary.json')
    assert len(rows)==389==summary['tests'];assert summary['family_tests']==1761
    for r in rows:
        assert r['p_bonferroni']==min(1,r['p_robust_conservative']*r['family_tests'])
        assert r['significant']==(r['p_bonferroni']<=.05)
        if r['winner']:
            assert r['winner']['score']==max(c['score'] for c in r['best_by_rule'])
            assert r['p_robust_conservative']==max(t['p_conservative'] for t in r['nulls'])
            for null in r['nulls']:
                if null['method']=='conservative_futility_screen':
                    assert null['p_conservative']==1
                    assert null['fixed_budget_p_lower_bound']>.05/r['family_tests']
    audio=load('audio/sound_patterns/manifest.json');seqs={s['id']:s for s in load('data/processed/sequences.json')};count=0
    for case in audio['cases']:
        seq=next(s for s in seqs.values() if s['khipu']==case['khipu'] and s['cord']==case['cord'] and all(t in s['tokens'] for t in case['source_tokens']))
        assert [seq['coordinates'][i] for i in case['coordinate_indices']]==case['physical_coordinates_cm']
        assert case['instrument_channel']==color_code(case['color'])%8
        for clip in case['files'].values():
            midi=mido.MidiFile(ROOT/clip['midi']);clock=0;on=[]
            for message in midi.tracks[0]:
                clock+=message.time
                if message.type=='note_on' and message.velocity>0:on.append((clock/960,message.note,message.channel))
            expected=sorted([(e['onset_seconds'],e['pitch_midi'],e['channel']) for e in clip['events']])
            assert len(expected)==len(on)
            for a,b in zip(expected,sorted(on)):
                assert abs(a[0]-b[0])<=1/960 and a[1:]==b[1:]
            assert all(e['hold_seconds']>0 for e in clip['events'])
            with wave.open(str(ROOT/clip['wav'])) as f:
                assert f.getnchannels()==1 and f.getframerate()==22050
                data=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2');assert np.any(data)
                expected_duration=max(e['onset_seconds']+e['hold_seconds'] for e in clip['events'])+.5
                assert abs(len(data)/22050-expected_duration)<1/22050+1e-8
            count+=1
    verse=audio['verse_demo'];assert len(verse['verses'])==8
    assert len({v['color'] for v in verse['verses']})==8
    for v in verse['verses']:assert v['channel']==color_code(v['color'])%8 and v['program']==PROGRAMS[v['channel']]
    midi=mido.MidiFile(ROOT/verse['midi']);assert sum(m.type=='note_on' and m.velocity>0 for t in midi.tracks for m in t)==sum(len(v['events']) for v in verse['verses'])
    with wave.open(str(ROOT/verse['wav'])) as f:assert f.getnframes()>0
    result=dict(status='passed',new_search_records=len(rows),family_tests=summary['family_tests'],new_audio_pairs=count+1,individually_traced_audio_pairs=count,
                verse_fragments=len(verse['verses']),original_plates=18,works_sourced=20,full_score_transcriptions_complete=0,source_files_verified=len(archived['records']),input_hashes_verified=len(inputs))
    (OUT/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
