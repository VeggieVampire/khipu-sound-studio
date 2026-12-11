"""A/B and stereo audifications: source-supported song vs explicit khipu scenario."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,wave,math
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent/'2026-12-11/khipu_comparisons'
SR=44100;BEAT=60/96;STEP=F(9,8)
def tone_clip(frequencies,onsets,durations):
    length=max(a+b for a,b in zip(onsets,durations))
    y=np.zeros(round((length+.5)*SR))
    for frequency,onset,duration in zip(frequencies,onsets,durations):
        start=round((.15+onset)*SR);count=round(duration*.97*SR);t=np.arange(count)/SR
        tone=(np.sin(2*np.pi*frequency*t)+.16*np.sin(4*np.pi*frequency*t)+.04*np.sin(6*np.pi*frequency*t))/1.2
        env=np.ones(count);attack=min(round(.012*SR),count//3);release=min(round(.035*SR),count//3)
        env[:attack]=np.sin(np.linspace(0,np.pi/2,attack))**2;env[-release:]=np.cos(np.linspace(0,np.pi/2,release))**2
        y[start:start+count]+=.55*tone*env
    return y
def write(name,y):
    assert np.isfinite(y).all() and np.max(np.abs(y))<1
    p=OUT/name;channels=1 if y.ndim==1 else y.shape[1];pcm=(y*32767).round().astype('<i2')
    with wave.open(str(p),'wb') as w:w.setnchannels(channels);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
    with wave.open(str(p),'rb') as w:assert w.getnframes()==len(y) and w.getnchannels()==channels and w.getframerate()==SR
    return dict(path=p.relative_to(ROOT).as_posix(),seconds=len(y)/SR,channels=channels,peak=float(np.max(np.abs(y))),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def digest(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cp='reports/transcription/E179a_passage01/best_five.json';tp='reports/transcription/tupamaro_comparisons/candidates.json'
    chimo=json.loads((ROOT/cp).read_text())[0]
    tupa=next(r for r in json.loads((ROOT/tp).read_text()) if r['candidate_id']=='Tupamaro-09')
    kp=json.loads((ROOT/'data/processed/khipus.json').read_text());cords={(k['id'],c['id']):c for k in kp for c in k['cords']}
    seq={s['id']:s for s in json.loads((ROOT/'data/processed/sequences.json').read_text())}
    records=[]
    for key,title,candidate,scorepath,candidatepath in [
        ('chimo','Bayle del Chimo vs KH0360 p29',chimo,'data/transcriptions/search_v1/E179a_passage01/events.json',cp),
        ('tupamaro','El Tupamaro vs KH0679 p35',tupa,'data/transcriptions/search_v1/E188/events.json',tp)]:
        lookup={e['event_id']:e for e in json.loads((ROOT/scorepath).read_text())['events']};events=[lookup[i] for i in candidate['music_event_ids']]
        assert all(e['strict_joint_monophonic_eligible'] for e in events)
        song_q=[F(e['bar_grid_onset_quarters']) for e in events];song_q=[q-song_q[0] for q in song_q]
        song_d=[F(e['duration_quarters']) for e in events];song_f=[440*2**((e['written_pitch_indices'][0]-69)/12) for e in events]
        s=seq[candidate['sequence_id']];ii=[s['event_ids'].index(i) for i in candidate['source_event_ids']]
        coords=[F(str(s['coordinates'][i])) for i in ii];assert coords==list(map(F,candidate['physical_coordinates_cm']))
        tokens=[s['tokens'][i] for i in ii];assert tokens==candidate['source_tokens']
        raw={k['raw']:k for k in cords[candidate['khipu'],candidate['cord']]['knots']};tw=[raw[t]['twist'] for t in tokens]
        assert tw==candidate['source_twists'] and all(t in ['S','Z'] for t in tw)
        direction=[(a=='Z')-(b=='Z') for a,b in zip(tw,tw[1:])]
        ranks=[0]
        for v in direction:ranks.append(ranks[-1]+v)
        k_f=[song_f[0]*float(STEP)**rank for rank in ranks]
        physical_gaps=[abs(b-a) for a,b in zip(coords,coords[1:])]
        # One global listening speed per pair, with no per-event timing adjustment.
        scale=song_q[-1]/sum(physical_gaps);k_q=[F(0)]
        for gap in physical_gaps:k_q.append(k_q[-1]+gap*scale)
        k_d=[b-a for a,b in zip(k_q,k_q[1:])]+[F(1)]
        assert k_q[-1]==song_q[-1]
        assert [int(math.copysign(1,b-a)) if b!=a else 0 for a,b in zip(ranks,ranks[1:])]==direction
        assert all((b-a)/gap==scale for a,b,gap in zip(k_q,k_q[1:],physical_gaps))
        song= tone_clip(song_f,[float(v)*BEAT for v in song_q],[float(v)*BEAT for v in song_d])
        khipu=tone_clip(k_f,[float(v)*BEAT for v in k_q],[float(v)*BEAT for v in k_d])
        ab=write(key+'_song_then_khipu.wav',np.concatenate([song,np.zeros(round(.8*SR)),khipu]))
        count=max(len(song),len(khipu));stereo=np.column_stack([np.pad(song,(0,count-len(song))),np.pad(khipu,(0,count-len(khipu)))])
        lr=write(key+'_song_left_khipu_right.wav',stereo);solo=write(key+'_khipu_only.wav',khipu)
        target=[(b>a)-(b<a) for a,b in zip([e['written_pitch_indices'][0] for e in events],[e['written_pitch_indices'][0] for e in events][1:])]
        records.append(dict(title=title,source_score=scorepath,score_sha256=digest(scorepath),candidate_path=candidatepath,candidate_sha256=digest(candidatepath),
            candidate_id=candidate['candidate_id'],song_event_ids=candidate['music_event_ids'],song_pitches=[e['written_pitches'][0] for e in events],
            song_onsets_quarters=list(map(str,song_q)),song_durations_quarters=list(map(str,song_d)),song_direction=target,
            khipu=candidate['khipu'],cord=candidate['cord'],source_workbook=candidate['source'],source_workbook_sha256=digest(candidate['source']),source_row=candidate['source_row'],source_event_ids=candidate['source_event_ids'],
            source_tokens=tokens,physical_coordinates_cm=list(map(str,coords)),physical_gaps_cm=list(map(str,physical_gaps)),twists=tw,
            khipu_direction=direction,khipu_relative_pitch_ranks=ranks,khipu_frequencies_hz=k_f,
            khipu_onsets_quarters=list(map(str,k_q)),khipu_duration_quarters=list(map(str,k_d)),global_quarters_per_cm=str(scale),
            direction_mismatches=[i+1 for i,(a,b) in enumerate(zip(direction,target)) if a!=b],
            timing_mismatches=[i+1 for i,(a,b) in enumerate(zip(k_q,song_q)) if a!=b],
            source_values_preserved=True,ab_audio=ab,stereo_audio=lr,khipu_only_audio=solo))
    manifest=dict(type='Hypothetical audification scenario, not recovered khipu music',date='2026-12-11',sample_rate=SR,
        fixed_direction_rule='S to Z descending; Z to S ascending; unchanged repeated',
        measured_timing='Relative physical gaps preserved exactly; one global scale makes first-to-last onset span equal to paired song. This is listening-speed normalization, not the previous first-gap search scale.',
        assumed_pitch_magnitude='Every rise multiplies frequency by9/8; fall by8/9. Assumed constant step, no magnitude recovered from knots.',
        assumed_start_pitch='Same initial playback frequency as the paired score excerpt, chosen solely for comparison.',
        assumed_note_holding='Continue until next knot instruction; final note one arbitrary quarter beat. Short synthesis release separates attacks.',
        playback='Soft synthetic tones,96 quarter beats/minute; score frequencies use A4=440Hz equal temperament. Neither historical tuning nor instrument identified.',
        mismatch_indexing='Direction mismatch indices are1-based transitions; timing mismatch indices are1-based note onsets after global span normalization.',
        listening_order='A/B files: song first,0.8second silence,then khipu. Stereo files: song left,khipu right,aligned start/end-note onsets.',
        validation='Raw knot tokens/coordinates and twists checked; fixed signs, relative gaps, strict song eligibility, finite/nonclipping samples and WAV format checked.',
        inputs=[dict(path=p,sha256=digest(p)) for p in ['data/processed/khipus.json','data/processed/sequences.json']],comparisons=records)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8',newline='\n')
    print(json.dumps([dict(title=r['title'],ab=r['ab_audio'],stereo=r['stereo_audio'],direction_mismatches=r['direction_mismatches'],timing_mismatches=r['timing_mismatches']) for r in records],indent=2))
if __name__=='__main__':main()
