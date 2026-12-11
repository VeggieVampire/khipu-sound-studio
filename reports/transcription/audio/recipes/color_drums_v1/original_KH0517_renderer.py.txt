"""Separate percussion hypothesis: color selects drum, knot positions select strikes."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import json,hashlib,wave
import numpy as np
ROOT=Path(__file__).resolve().parents[3];BASE=Path(__file__).resolve().parent/'2026-12-11/KH0517_six_cords';OUT=BASE/'color_drums';SR=44100
def digest(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def frames(p):
    with wave.open(str(ROOT/p),'rb') as w:assert w.getframerate()==SR;return w.getnframes()
def drum(color):
    t=np.arange(round(.65*SR))/SR;rng=np.random.default_rng(517 if color=='AB' else 518);noise=rng.normal(0,1,len(t))
    if color=='AB':
        phase=2*np.pi*(160*t+65*.02*(1-np.exp(-t/.02)))
        y=(np.sin(phase)+.42*np.sin(2*phase)+.17*np.sin(3*phase))*np.exp(-t/.15)+.10*noise*np.exp(-t/.018)
    else:
        phase=2*np.pi*(330*t+55*.012*(1-np.exp(-t/.012)))
        high=noise-np.concatenate([[0],noise[:-1]])
        y=(.70*np.sin(phase)+.23*np.sin(2*phase))*np.exp(-t/.11)+.27*high*np.exp(-t/.065)
    attack=round(.002*SR);tail=round(.025*SR);y[:attack]*=np.linspace(0,1,attack);y[-tail:]*=np.linspace(1,0,tail)
    return y/np.max(np.abs(y))
def master(y):
    # Audible mono master. This affects sound level, never the event schedule.
    z=np.tanh(y*(3/np.max(np.abs(y))))
    return z*(.95/np.max(np.abs(z)))
def save(name,y,repeats):
    pcm=np.rint(master(y)*32767).astype('<i2');assert np.max(np.abs(pcm.astype(np.int32)))<32767
    p=OUT/name
    with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes()*repeats)
    with wave.open(str(p),'rb') as w:
        assert w.getnframes()==len(pcm)*repeats and w.getnchannels()==1 and w.getframerate()==SR
        data=w.readframes(w.getnframes());block=pcm.tobytes();assert all(data[i*len(block):(i+1)*len(block)]==block for i in range(repeats))
    return dict(path=p.relative_to(ROOT).as_posix(),seconds=len(pcm)*repeats/SR,cycles=repeats,peak=float(np.max(np.abs(pcm.astype(np.int32))))/32767,
        rms=float(np.sqrt(np.mean((pcm.astype(float)/32767)**2))),sha256=digest(p.relative_to(ROOT).as_posix()),identical_loop_blocks=True)
def main():
    OUT.mkdir(parents=True,exist_ok=True);src=BASE/'manifest.json';old=json.loads(src.read_text())
    kp=json.loads((ROOT/'data/processed/khipus.json').read_text());k=next(k for k in kp if k['id']=='KH0517');cords={c['id']:c for c in k['cords']}
    hits={color:drum(color) for color in ['AB','W:AB']};tracks=[];log=[];counts=Counter()
    for record in old['records']:
        c=cords[record['cord']];assert [n['raw'] for n in c['knots']]==record['raw_tokens'];assert c['color']==record['color']
        assert len(c['knots'])==4
        color=c['color'];assert color in hits;sample=hits[color];y=np.zeros(frames(record['audio']['path']))
        for i,(n,onset) in enumerate(zip(c['knots'],record['onsets_seconds'])):
            assert F(onset)==(F(str(n['position_cm']))-F(str(c['knots'][0]['position_cm'])))*F(9,20)
            start=round((.1+float(F(onset)))*SR);assert start+len(sample)<=len(y)
            y[start:start+len(sample)]+=sample;counts[color]+=1
            log.append(dict(cord=c['id'],color=color,drum='low drum' if color=='AB' else 'higher drum',knot_event_id=record['source_event_ids'][i],raw_token=n['raw'],
                position_cm=str(F(str(n['position_cm']))),onset_relative_seconds=onset,audio_start_frame=start,audio_start_seconds=start/SR,velocity=1,
                source_row=c['source_row'],knot_type=n['type'],turn_count=n['count_or_turns'],recorded_twist=n['twist']))
        tracks.append(y)
    assert len(log)==24 and counts=={'AB':16,'W:AB':8}
    cycle=np.zeros(max(map(len,tracks)))
    for y in tracks:cycle[:len(y)]+=y
    sequential=[]
    for y in tracks:sequential.extend([y,np.zeros(round(.6*SR))])
    ordered=np.concatenate(sequential[:-1])
    # Original cycle/frame lengths retained, including the previously declared listening gaps.
    assert len(cycle)==frames(old['outputs']['together']['path'])
    assert len(ordered)==frames(old['outputs']['sequential']['path'])
    outputs=dict(together=save('color_drums_together_looped.wav',cycle,24),sequential=save('color_drums_one_after_another_looped.wav',ordered,4),
        together_single=save('color_drums_together_once.wav',cycle,1),sequential_single=save('color_drums_one_after_another_once.wav',ordered,1))
    manifest=dict(hypothesis='Color-assigned percussion: one equal-velocity strike per recorded knot. Separate scenario from S/Z pitched audification.',
        khipu='KH0517',cords=[r['cord'] for r in old['records']],cord_count=6,knot_events_per_cycle=24,
        color_drums={'AB':dict(sound='synthetic low drum',hits=16),'W:AB':dict(sound='synthetic higher drum',hits=8)},
        timing='Exact prior knot-relative schedule:0.45seconds/cm,first knots aligned at0.1second. No quantization to a beat grid or per-cord speed fitting.',
        loop_boundaries='Exact prior cycle lengths: both simultaneous and sequential cycles retain original playback boundaries. Wrap interval and inter-cord pauses are listening choices,not measured closing knots.',
        playback_assumptions='Color-to-drum identities and drum decay are illustrative. First-knot alignment is an audition assumption. No extra beat,fill,accent or synthetic knot added.',
        mastering='Mono with fixed soft limiting and95percent full-scale peak for audibility. Equal event velocity before mixing; coincident knots remain coincident.',
        twist_policy='Recorded S/Z retained in event log but not used for pitched direction in this separate percussion scenario. Knot types/counts do not select accents or added strikes.',
        song_inputs_used=False,events=log,outputs=outputs,
        inputs=[dict(path=p,sha256=digest(p)) for p in [src.relative_to(ROOT).as_posix(),'data/processed/khipus.json','data/raw/fieldguide/KH0517.xlsx']],
        validation='24 raw knots and colors checked; relative positions/times unchanged; exact prior audio cycle lengths; identical repeated PCM blocks; WAV frames/rate/channels and nonclipping levels checked.')
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8',newline='\n')
    (OUT/'continuous_player.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><title>KH0517 color drum loops</title>
<style>body{font:18px/1.5 system-ui;margin:32px;max-width:760px}audio{display:block;width:100%;margin:12px 0 28px}</style>
<h1>KH0517 color drum loops</h1><p>AB:low drum. W:AB:higher drum. Press play; repeats until paused.</p>
<h2>Cords together</h2><audio controls loop preload="metadata" src="color_drums_together_once.wav"></audio>
<h2>One cord after another</h2><audio controls loop preload="metadata" src="color_drums_one_after_another_once.wav"></audio>
<p>Measured knot spacing retained. Drum identities and cross-cord alignment are listening assumptions. No song alignment or added fills.</p></html>''',encoding='utf8',newline='\n')
    print(json.dumps(dict(colors=dict(counts),events=24,outputs=outputs),indent=2))
if __name__=='__main__':main()
