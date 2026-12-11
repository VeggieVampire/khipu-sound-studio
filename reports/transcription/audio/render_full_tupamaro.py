"""Complete written-score edition scenario beside the complete eight-knot cord.

Uncertain normalized edition values are expressly used for listening, not promoted
to strict data. The short cord is never repeated or extended to fill the song.
"""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,wave
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent/'2026-12-11/full_tupamaro';SR=44100
SCORE='data/transcriptions/E188_complete/events.json'
KDIR='reports/transcription/audio/2026-12-11/khipu_comparisons'
def digest(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def seconds(q):
    q=F(q)
    return float(min(q,F(16)))*60/96+float(max(q-F(16),F(0)))*60/64
def save(name,y):
    assert np.isfinite(y).all() and np.max(np.abs(y))<1
    p=OUT/name;channels=1 if y.ndim==1 else y.shape[1]
    with wave.open(str(p),'wb') as w:
        w.setnchannels(channels);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).round().astype('<i2').tobytes())
    with wave.open(str(p),'rb') as w:assert w.getnframes()==len(y) and w.getnchannels()==channels and w.getframerate()==SR
    return dict(path=p.relative_to(ROOT).as_posix(),seconds=len(y)/SR,channels=channels,peak=float(np.max(np.abs(y))),sha256=digest(p.relative_to(ROOT).as_posix()))
def main():
    OUT.mkdir(parents=True,exist_ok=True);score=json.loads((ROOT/SCORE).read_text());events=score['events']
    assert len(events)==307 and len(score['measure_coverage'])==99 and score['metadata']['written_measures']==33
    assert sum(len(e['normalized']['pitches']) for e in events)==319
    assert max(F(e['normalized']['onset_quarters'])+F(e['normalized']['duration_quarters']) for e in events)==66
    gain={'violin':.28,'voice':.20,'bass':.24};harm={'violin':(.25,.09),'voice':(.08,.02),'bass':(.20,.08)}
    song=np.zeros(round((seconds(66)+.5)*SR));log=[]
    for e in events:
        n=e['normalized'];q=F(n['onset_quarters']);d=F(n['duration_quarters']);on=seconds(q);duration=seconds(q+d)-on
        log.append(dict(event_id=e['event_id'],part=e['part'],measure=e['measure'],kind=e['kind'],onset_seconds=on+.15,duration_seconds=duration,
            edition_pitches=n['pitches'],edition_duration_quarters=n['duration_quarters'],strict_pitch_eligible=e['strict_pitch_eligible'],strict_rhythm_eligible=e['strict_rhythm_eligible']))
        if e['kind']=='rest':continue
        start=round((on+.15)*SR);count=round(duration*.97*SR);t=np.arange(count)/SR
        envelope=np.ones(count);attack=min(round(.012*SR),count//3);release=min(round(.045*SR),count//3)
        envelope[:attack]=np.sin(np.linspace(0,np.pi/2,attack))**2;envelope[-release:]=np.cos(np.linspace(0,np.pi/2,release))**2
        a,b=harm[e['part']]
        for pitch in n['pitches_midi']:
            frequency=440*2**((pitch-69)/12)
            tone=(np.sin(2*np.pi*frequency*t)+a*np.sin(4*np.pi*frequency*t)+b*np.sin(6*np.pi*frequency*t))/(1+a+b)
            song[start:start+count]+=gain[e['part']]*tone*envelope/np.sqrt(len(n['pitches_midi']))
    assert np.max(np.abs(song))<1
    kmanifest=json.loads((ROOT/f'{KDIR}/manifest.json').read_text());comparison=next(r for r in kmanifest['comparisons'] if r['khipu']=='KH0679')
    kp=json.loads((ROOT/'data/processed/khipus.json').read_text());cord=next(c for k in kp if k['id']=='KH0679' for c in k['cords'] if c['id']=='p35')
    assert [k['raw'] for k in cord['knots']]==comparison['source_tokens'] and len(cord['knots'])==8
    kpath=comparison['khipu_only_audio']['path'];assert digest(kpath)==comparison['khipu_only_audio']['sha256']
    with wave.open(str(ROOT/kpath),'rb') as w:
        assert w.getframerate()==SR and w.getnchannels()==1 and w.getsampwidth()==2
        khipu=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)/32767
    full=save('full_score_once.wav',song)
    pause=np.zeros(round(1.2*SR));ab=save('full_score_then_complete_cord.wav',np.concatenate([song,pause,khipu]))
    alignment=seconds(F('27/4'));right=np.zeros(len(song));offset=round(alignment*SR)
    assert offset+len(khipu)<=len(right)
    right[offset:offset+len(khipu)]=khipu
    stereo=save('full_score_left_candidate_cord_right.wav',np.column_stack([song,right]))
    unknown_pitch=[e['event_id'] for e in events if e['kind']!='rest' and not e['strict_pitch_eligible']]
    unknown_timing=[e['event_id'] for e in events if not e['strict_rhythm_eligible']]
    assert len(unknown_pitch)==17 and len(unknown_timing)==156
    (OUT/'rendered_events.json').write_text(json.dumps(log,indent=2),encoding='utf8',newline='\n')
    manifest=dict(type='Full E188 written-score edition listening scenario plus short complete candidate cord; not a whole-song khipu reconstruction',
        work='E188 Tonada el Tupamaro',written_measures=33,parts=['violin','voice melody synthesized instrumentally without words','bass'],
        event_records=307,noteheads=319,rests=8,repeat_policy='One written pass; unresolved end repeat not unfolded.',
        score_scenario='Normalized edition pitches and candidate triplet durations used, including explicitly flagged readings. Original strict exports unchanged.',
        uncertain_pitch_event_ids=unknown_pitch,uncertain_timing_event_ids=unknown_timing,
        playback=dict(sample_rate=SR,tempi=[dict(measure=1,quarters_per_minute=96),dict(measure=9,quarters_per_minute=64)],
            tempo_status='Listening choices for Allegro/Grave, not historical metronome markings.',pitch_reference='A4=440Hz equal temperament for playback only.',
            timbres='Synthetic harmonically weighted tones; no historical voice/instrument reconstruction. Fixed part balance.',lyric_synthesis=False),
        khipu_scope=dict(khipu='KH0679',cord='p35',complete_recorded_cord=True,knot_events=8,whole_khipu=False,whole_song_match=False,
            continuation_fabricated=False,cord_repeats=0,matching_song_event_ids=comparison['song_event_ids'],
            audification_assumptions='Unchanged prior clip: fixed S/Z sign rule, measured relative gaps; assumed9/8 rise,8/9 fall,initial pitch anchor and last-note hold. One global comparison speed.',
            source_audio=kpath,source_audio_sha256=digest(kpath)),
        listening=dict(ab='Complete score first,1.2second pause,then complete eight-knot cord once.',
            ab_cord_section_starts_seconds=(len(song)+len(pause))/SR,
            stereo='Full score left; eight-knot cord right only at candidate passage. Remaining right-channel silence is missing coverage, not decoded rests.',
            stereo_cord_first_note_seconds=alignment+.15,stereo_cord_audio_offset_seconds=alignment),
        files=dict(score=full,ab=ab,stereo=stereo),
        inputs=[dict(path=p,sha256=digest(p)) for p in [SCORE,f'{KDIR}/manifest.json','data/processed/khipus.json']],
        validation='All33 bars/3 parts represented;307 events/319 noteheads/8 rests; uncertainty counts retained; complete raw eight-token cord verified; WAV format/frame counts and finite/nonclipping samples checked.')
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8',newline='\n')
    print(json.dumps(dict(files=manifest['files'],uncertain_pitch_events=len(unknown_pitch),uncertain_timing_events=len(unknown_timing),cord_tokens=8),indent=2))
if __name__=='__main__':main()
