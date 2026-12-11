"""Listening illustrations from strict written values; no khipu melody inferred."""
from pathlib import Path
from fractions import Fraction as F
import json,math,wave,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent/'2026-12-11'
SR=44100;BPM=96
def render(events):
    origin=F(events[0]['bar_grid_onset_quarters'])
    length=float(max(F(e['bar_grid_onset_quarters'])+F(e['duration_quarters']) for e in events)-origin)*60/BPM
    y=np.zeros(round((length+.5)*SR))
    for e in events:
        assert e['strict_joint_monophonic_eligible'] and len(e['written_pitch_indices'])==1
        start=round((.15+float(F(e['bar_grid_onset_quarters'])-origin)*60/BPM)*SR)
        duration=float(F(e['duration_quarters']))*60/BPM
        count=round(duration*.97*SR);t=np.arange(count)/SR
        frequency=440*2**((e['written_pitch_indices'][0]-69)/12)
        tone=(np.sin(2*np.pi*frequency*t)+.16*np.sin(4*np.pi*frequency*t)+.04*np.sin(6*np.pi*frequency*t))/1.2
        envelope=np.ones(count);attack=min(round(.012*SR),count//3);release=min(round(.035*SR),count//3)
        envelope[:attack]=np.sin(np.linspace(0,np.pi/2,attack))**2
        envelope[-release:]=np.cos(np.linspace(0,np.pi/2,release))**2
        y[start:start+count]+=.55*tone*envelope
    # Playback repetition aids listening; not an added historical score repeat.
    return np.concatenate([y,np.zeros(round(.7*SR)),y])
def write(name,y):
    assert np.isfinite(y).all() and np.max(np.abs(y))<1
    p=OUT/name;pcm=(y*32767).round().astype('<i2')
    with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
    with wave.open(str(p),'rb') as w:
        assert w.getnframes()==len(y) and w.getframerate()==SR and w.getsampwidth()==2
    return dict(path=p.relative_to(ROOT).as_posix(),seconds=len(y)/SR,peak=float(np.max(np.abs(y))),rms=float(np.sqrt(np.mean(y*y))),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    first='data/transcriptions/search_v1/E179a_passage01/events.json'
    second='data/transcriptions/search_v1/E188/events.json'
    a=[e for e in json.loads((ROOT/first).read_text())['events'] if e['kind']=='note']
    ids=['E188:violin:m4:e4','E188:violin:m4:e5','E188:violin:m5:e1','E188:violin:m5:e2','E188:violin:m5:e3','E188:violin:m5:e4','E188:violin:m6:e1','E188:violin:m6:e2']
    lookup={e['event_id']:e for e in json.loads((ROOT/second).read_text())['events']};b=[lookup[i] for i in ids]
    records=[];audio=[]
    for name,title,source,events in [('bayle_del_chimo.wav','Bayle del Chimo: primary bar2 and bar3 first note',first,a),('tupamaro.wav','El Tupamaro: violin m4–6 selected eight-note passage',second,b)]:
        y=render(events);audio.append(y);r=write(name,y)
        r.update(title=title,input=source,input_sha256=hashlib.sha256((ROOT/source).read_bytes()).hexdigest(),event_ids=[e['event_id'] for e in events],
            pitches=[e['written_pitches'][0] for e in events],durations_quarters=[e['duration_quarters'] for e in events],validation='All notes satisfy strict joint pitch/timing eligibility; WAV frames, rate, finite samples and nonclipping peak verified.')
        records.append(r)
    combined=write('both_passages.wav',np.concatenate([audio[0],np.zeros(SR),audio[1]]))
    manifest=dict(date='2026-12-11',type='Score-transcription listening illustrations; not decoded khipu music',sample_rate=SR,tempo_quarters_per_minute=BPM,
        playback_pitch='12-tone equal temperament, A4=440Hz; listening convention, not historical tuning claim',timbre='Soft synthetic harmonic tone; no historical instrument identification',
        articulation='97 percent note gate with brief attack/release; relative onset positions preserved',repeat='Each excerpt played twice, with listening pauses; no historical repeat inferred',
        uncertainty='Unresolved terminal Chimo rest duration excluded. No missing or ambiguous pitch/timing filled. Exact historical tuning, tempo, timbre and performance remain unknown.',clips=records,combined=combined)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8',newline='\n')
    print(json.dumps(dict(clips=records,combined=combined),indent=2))
if __name__=='__main__':main()
