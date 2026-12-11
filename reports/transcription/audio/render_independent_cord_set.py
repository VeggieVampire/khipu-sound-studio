"""Song-independent audification of six complete recorded KH0517 cords."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,wave
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent/'2026-12-11/KH0517_six_cords'
IDS=['p180s1','p180s1s1','p181s1','p181s1s1','p182s1','p182s1s1']
SR=44100;SECONDS_PER_CM=F(9,20);BASE_HZ=220;STEP=F(9,8);FINAL_HOLD=F(3,5)
def digest(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(name,y):
    assert np.isfinite(y).all() and np.max(np.abs(y))<1
    p=OUT/name;channels=1 if y.ndim==1 else y.shape[1]
    with wave.open(str(p),'wb') as w:w.setnchannels(channels);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).round().astype('<i2').tobytes())
    with wave.open(str(p),'rb') as w:assert w.getnframes()==len(y) and w.getnchannels()==channels and w.getframerate()==SR
    return dict(path=p.relative_to(ROOT).as_posix(),seconds=len(y)/SR,channels=channels,peak=float(np.max(np.abs(y))),sha256=digest(p.relative_to(ROOT).as_posix()))
def render(onsets,durations,frequencies,color):
    y=np.zeros(round((float(onsets[-1]+durations[-1])+.4)*SR))
    for onset,duration,frequency in zip(onsets,durations,frequencies):
        start=round((.1+float(onset))*SR);count=round(float(duration)*.97*SR);t=np.arange(count)/SR
        # Color partitions playback timbre only; this is not an identified historical assignment.
        if color=='AB':tone=(np.sin(2*np.pi*frequency*t)+.13*np.sin(4*np.pi*frequency*t))/1.13
        else:tone=(np.sin(2*np.pi*frequency*t)+.30*np.sin(4*np.pi*frequency*t)+.08*np.sin(6*np.pi*frequency*t))/1.38
        env=np.ones(count);a=min(round(.012*SR),count//3);r=min(round(.035*SR),count//3)
        env[:a]=np.sin(np.linspace(0,np.pi/2,a))**2;env[-r:]=np.cos(np.linspace(0,np.pi/2,r))**2
        y[start:start+count]+=.42*tone*env
    return y
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    source='data/processed/khipus.json';seqsource='data/processed/sequences.json'
    k=next(k for k in json.loads((ROOT/source).read_text()) if k['id']=='KH0517')
    seq=json.loads((ROOT/seqsource).read_text());cords={c['id']:c for c in k['cords']};records=[];clips=[]
    sequential_start=0.;sequential=[]
    for cid in IDS:
        c=cords[cid];knots=c['knots'];assert len(knots)==4 and all(n['eligible'] and n['twist'] in ['S','Z'] for n in knots)
        s=next(s for s in seq if s['khipu']==k['id'] and s['cord']==cid and s['kind']=='individual_knot')
        assert s['tokens']==[n['raw'] for n in knots] and len(s['tokens'])==len(knots)
        positions=[F(str(n['position_cm'])) for n in knots];assert positions==[F(str(v)) for v in s['coordinates']]
        assert all(b>a for a,b in zip(positions,positions[1:]))
        twists=[n['twist'] for n in knots];direction=[(a=='Z')-(b=='Z') for a,b in zip(twists,twists[1:])]
        ranks=[0]
        for v in direction:ranks.append(ranks[-1]+v)
        onsets=[(p-positions[0])*SECONDS_PER_CM for p in positions];durations=[b-a for a,b in zip(onsets,onsets[1:])]+[FINAL_HOLD]
        frequencies=[BASE_HZ*float(STEP)**r for r in ranks]
        assert all((b-a)/(p2-p1)==SECONDS_PER_CM for a,b,p1,p2 in zip(onsets,onsets[1:],positions,positions[1:]))
        assert [(b>a)-(b<a) for a,b in zip(frequencies,frequencies[1:])]==direction
        audio=render(onsets,durations,frequencies,c['color']);clips.append(audio);solo=write(cid+'.wav',audio)
        sequential.append(audio);sequential.append(np.zeros(round(.6*SR)))
        records.append(dict(cord=cid,parent=c['parent'],source_row=c['source_row'],color=c['color'],sequence_id=s['id'],source_event_ids=s['event_ids'],
            raw_tokens=s['tokens'],positions_cm=list(map(str,positions)),twists=twists,direction=direction,pitch_ranks=ranks,frequencies_hz=frequencies,
            onsets_seconds=list(map(str,onsets)),durations_seconds=list(map(str,durations)),complete_recorded_cord=True,notes=c['raw']['Notes'],
            knot_types=[n['type'] for n in knots],turn_counts=[n['count_or_turns'] for n in knots],sequential_clip_start_seconds=sequential_start,audio=solo))
        sequential_start+=(len(audio)+round(.6*SR))/SR
    ordered=write('six_cords_one_after_another.wav',np.concatenate(sequential[:-1]))
    count=max(map(len,clips));stereo=np.zeros((count,2))
    for i,y in enumerate(clips):
        pan=i/(len(clips)-1);stereo[:len(y),0]+=y*np.cos(pan*np.pi/2)/len(clips);stereo[:len(y),1]+=y*np.sin(pan*np.pi/2)/len(clips)
    together=write('six_cords_together.wav',stereo)
    # Three bundles are an additional listening view of the recorded parent/child relationships.
    paired=[]
    for i in range(0,len(clips),2):
        n=max(len(clips[i]),len(clips[i+1]));paired.append(np.column_stack([np.pad(clips[i],(0,n-len(clips[i]))),np.pad(clips[i+1],(0,n-len(clips[i+1])))]));paired.append(np.zeros((round(.6*SR),2)))
    pairs=write('three_parent_child_pairs.wav',np.concatenate(paired[:-1]))
    manifest=dict(type='Independent khipu audification scenario; no music score inputs',khipu=k['id'],alias=k['metadata']['Aliases'],selection='Six complete recorded subsidiary cords around p180–p182; selected for measured coverage, not a song match.',
        cord_count=6,knot_event_count=sum(len(r['raw_tokens']) for r in records),whole_khipu=False,
        fixed_rules=dict(timing='Physical gaps control relative onset spacing.',descending='S to Z',ascending='Z to S',repeat='Unchanged knot twist repeats pitch.'),
        playback_assumptions=dict(starting_frequency_hz=BASE_HZ,pitch_step_ratio=str(STEP),seconds_per_cm=str(SECONDS_PER_CM),final_note_hold_seconds=str(FINAL_HOLD),
            starting_pitch_reset='Each cord begins at220Hz. Chosen independently of any score.',color='AB and W:AB use different synthetic timbres. Historical instrument identities unknown; no color-dependent pitch offsets.',
            holds='Hold until next instruction, with short attack/release. Final hold is arbitrary.',
            sequence='Cords follow listed catalog order with0.6second listening pauses, not encoded pauses.',
            simultaneous='First knots aligned for audition; cross-cord synchronization unknown. Stereo panning is a listening aid.',
            parent_child_view='Three recorded parent/child pairs played successively; parent left,child right. This is not a tested complementary decoding.',loops=0),
        song_alignment_used=False,song_pitches_used=False,song_timing_used=False,counts_used_as_pitch_magnitudes=False,
        records=records,outputs=dict(sequential=ordered,together=together,pairs=pairs),
        inputs=[dict(path=p,sha256=digest(p)) for p in [source,seqsource,k['source']]],
        validation='All24 raw knot records matched sequence tokens/coordinates; complete cords/no missing S/Z; fixed signs and constant physical time scale checked; no clipping/NaNs and WAV frames/rate/channels checked.',
        limitation='This makes the rules audible. Starting pitch, interval size, absolute speed, timbre and cross-cord scheduling are unverified playback assumptions.')
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8',newline='\n')
    print(json.dumps(dict(khipu=k['id'],cords=IDS,events=manifest['knot_event_count'],outputs=manifest['outputs']),indent=2))
if __name__=='__main__':main()
