"""Fixed-rule experimental sonification and scientific comparison figures."""
from pathlib import Path
import csv,hashlib,json,math,wave
import numpy as np
import mido
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
SCALE=[60,62,64,67,69]
PROGRAMS=[73,12,75,53,11,68,70,10]

def color_code(color):return int.from_bytes(hashlib.sha256(str(color or 'unknown').encode()).digest()[:4],'big')

def write_audio(events,stem,programs=None):
    """events=(seconds, MIDI note, channel, duration). Synthesized PCM, no samples."""
    rate=22050;end=max((t+d for t,n,ch,d in events),default=0)+.5
    signal=np.zeros(int(end*rate),dtype=float)
    midi=mido.MidiFile(ticks_per_beat=480);track=mido.MidiTrack();midi.tracks.append(track)
    track.append(mido.MetaMessage('track_name',name='EXPERIMENTAL SONIFICATION - NOT RECONSTRUCTED INCA MUSIC'))
    track.append(mido.MetaMessage('set_tempo',tempo=500000))
    for channel,program in enumerate(PROGRAMS if programs is None else programs):track.append(mido.Message('program_change',channel=channel,program=program))
    pending=[]
    for t,n,ch,d in events:
        pending += [(round(t*960),mido.Message('note_on',note=int(n),velocity=70,channel=ch)),(round((t+d)*960),mido.Message('note_off',note=int(n),velocity=0,channel=ch))]
        a=int(t*rate);count=int(d*rate);time=np.arange(count)/rate
        frequency=440*2**((n-69)/12)
        tone=np.sin(2*np.pi*frequency*time)+(.08+.05*(ch%8))*np.sin(2*np.pi*2*frequency*time)+(.025*(ch%4))*np.sin(2*np.pi*3*frequency*time)
        if ch==9:tone=np.sin(2*np.pi*(frequency*time+15*time*time))*np.exp(-time*28)
        else:tone*=np.minimum(time/.015,1)*np.exp(-time*8)
        signal[a:a+count]+=.18*tone[:len(signal[a:a+count])]
    last=0
    for tick,msg in sorted(pending,key=lambda x:(x[0],x[1].type=='note_on')):
        track.append(msg.copy(time=tick-last));last=tick
    midi.save(stem.with_suffix('.mid'))
    peak=max(1,float(np.max(np.abs(signal))))
    with wave.open(str(stem.with_suffix('.wav')),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes((signal/peak*30000).astype('<i2').tobytes())

def make_audio():
    sequences=json.loads((ROOT/'data/processed/sequences.json').read_text(encoding='utf8'))
    out=ROOT/'audio';out.mkdir(exist_ok=True);manifest=[]
    for kh in [f'KH{x:04}' for x in range(323,330)]:
        vertical=[s for s in sequences if s['khipu']==kh and s['kind']=='individual_knot']
        horizontal=[s for s in sequences if s['khipu']==kh and s['kind']=='group_boundary_proxy']
        longest=max(vertical,key=lambda s:len(s['coordinates']),default=None)
        group=max(horizontal,key=lambda s:len(s['coordinates']),default=None)
        for mode in ['rhythm','pentatonic','reverse','simultaneous','horizontal','alternating','combined','color']:
            chosen=([group] if mode=='horizontal' else ([longest] if mode in ['rhythm','pentatonic','reverse','color'] else vertical[:16]))
            chosen=[s for s in chosen if s]
            if not chosen:continue
            events=[];source_events=[]
            for vi,s in enumerate(chosen):
                coords=s['coordinates'];coords=coords[::-1] if mode=='reverse' else coords
                for i,x in enumerate(coords):
                    origin=coords[0]
                    seconds=abs(x-origin)*.15
                    if mode=='alternating':seconds+=vi*.5
                    # Combined mode uses measured group-start offsets, mapped by parent pendant.
                    offset=0
                    if mode=='combined' and group:
                        import re
                        parent=int(re.search(r'p(\d+)',s['cord'])[1])
                        for label,gx in zip(group['event_ids'],group['coordinates']):
                            nums=[int(z) for z in re.findall(r'\d+',label)]
                            if nums and min(nums)<=parent<=max(nums):offset=gx*.15;break
                        seconds+=offset
                    h=color_code(s.get('color'));pitch=36 if mode in ['rhythm','horizontal','reverse'] else SCALE[(int(math.floor(x)) if mode!='color' else h)%5]
                    channel=9 if mode in ['rhythm','horizontal','reverse'] else vi%8
                    events.append((seconds,pitch,channel,.16));source_events.append(dict(sequence=s['id'],coordinate_cm=x,onset_seconds=seconds,note=pitch,channel=channel))
            name=f'{kh}_{mode}_EXPERIMENTAL';write_audio(events,out/name)
            manifest.append(dict(name=name,khipu=kh,mode=mode,wav=f'audio/{name}.wav',midi=f'audio/{name}.mid',events=source_events,
                                 rule='v1: 0.15 seconds per cm; subtract each run origin; 0.16s notes; GM percussion note 36; C pentatonic indexed by floor(cm) mod 5, or SHA256 color mod 5; simultaneous/alternating/combined use first 16 eligible source runs in source order; alternating offsets 0.5s per run; combined offsets by recorded pendant-group start, never interpolated individual attachments; MIDI zero-based programs by channels 0-7: 73,12,75,53,11,68,70,10; WAV timbres vary second/third harmonics deterministically by channel',
                                 label='Experimental sonification, not authentic reconstructed Inca music'))
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8');return manifest

def figures():
    rows=json.loads((ROOT/'reports/matches.json').read_text(encoding='utf8'))
    chosen=[]
    for kind in ['individual_knot','group_boundary_proxy']:
        pool=[r for r in rows if r['kind']==kind]
        if pool:chosen.append(sorted(pool,key=lambda r:(-r['event_count'],r['rms_log_distance']))[0])
    for r in chosen:
        fig,ax=plt.subplots(2,1,figsize=(12,7),layout='constrained')
        x=np.arange(1,r['event_count'])
        ax[0].plot(x,r['khipu_ratios'],'o-',label='Physical spacing / geometric mean',color='#a14e2c')
        ax[0].plot(x,r['music_ratios'],'s--',label=f"{r['song']} / {r['voice']}",color='#177a79')
        ax[0].set(xlabel='Adjacent event interval',ylabel='Relative interval',title=f"{r['khipu']} ({r['alias']}) / {r['cord']} · {r['event_count']} events · {r['kind']}");ax[0].legend()
        for y,key,label in [(1,'khipu_ratios','Khipu'),(0,'music_ratios','Score')]:
            times=np.r_[0,np.cumsum(r[key])];times/=times[-1]
            ax[1].eventplot(times,lineoffsets=y,linelengths=.6,colors='#a14e2c' if y else '#177a79')
        ax[1].set(yticks=[0,1],yticklabels=['Score','Khipu'],xlabel='Relative cumulative time',title=f"Measures {r['measure_start']}–{r['measure_end']}; RMS log distance {r['rms_log_distance']:.4f}; Holm p={r['p_holm_gap_order']:.3f}")
        fig.suptitle('EXPLORATORY COMPARISON · similarity does not establish musical encoding',fontsize=12)
        fig.savefig(ROOT/f"reports/comparison_{r['kind']}.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4),layout='constrained')
    for kind in ['individual_knot','group_boundary_proxy']:
        ax.hist([r['rms_log_distance'] for r in rows if r['kind']==kind],bins=25,alpha=.5,label=kind)
    ax.set(xlabel='Best RMS log distance (smaller = closer)',ylabel='Sequence × event-count tests',title='Selected similarities across the screened corpus');ax.legend();fig.savefig(ROOT/'reports/score_distribution.png',dpi=160);plt.close(fig)

if __name__=='__main__':
    print('Audio exports:',len(make_audio()));figures()
