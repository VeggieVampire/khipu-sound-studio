"""Explicit manual rhythm transcription of the downloaded edition, measures 1-20.

Quarter-note units; r=rest, t=tied continuation (no new onset).
Pitch audited only for measures 1-6; later events deliberately carry null pitch.
Repeats are not unfolded. This is a modern edition of a colonial work, not a 1631 facsimile.
"""
from pathlib import Path
import json,csv
ROOT=Path(__file__).resolve().parents[1]
COMMON=['3 1','1 1 1 1','2 2','3 1','1 1 1 1','2 2']
PARTS={
 'soprano':COMMON+['r1 .5 .5 2','t1 1 1 1','4','4','r1 .5 .5 2','t1 1 1 1','t1 1 2','r1 .5 .5 2','t1 1 1 1','2 2','r2 2','t1 1 2','t2 1 1','4'],
 'alto':COMMON+['r1 .5 .5 2','t1 1 2','t1 .5 .5 2','4','r1 .5 .5 2','t1 1 1 1','2 2','r1 .5 .5 2','t1 1 1 1','t1 1 2','r2 2','4','4','4'],
 'tenor':COMMON+['r1 .5 .5 1 1','1 1 2','t2 2','4','r1 .5 .5 2','t1 1 1 1','t1 1 2','r1 .5 .5 2','t1 1 1 1','2 2','r2 2','3 1','2 1 1','4'],
 'bass':COMMON+['r1 .5 .5 2','t1 1 1 1','4','4','r1 .5 .5 2','t1 1 1 1','2 2','r1 .5 .5 2','t1 1 1 1','2 2','r2 2','t1 1 1 1','4','t4']}
PITCHES={
 'soprano':[62,62,65,65,67,67,69,69,74,74,72,72,70,70,69,69],
 'alto':[62,62,62,62,60,60,65,65,65,65,65,65,67,67,65,65],
 'tenor':[57,58,57,57,55,55,60,60,58,58,53,53,58,58,62,62],
 'bass':[50,43,50,50,52,52,53,53,46,46,45,45,43,43,50,50]}

def transcribe():
    parts=[]
    for voice,bars in PARTS.items():
        events=[];rests=[];time=0;pi=0
        for bar,code in enumerate(bars,1):
            offset=0
            for token in code.split():
                typ=token[0] if token[0] in 'rt' else 'n'
                duration=float(token[1:] if typ in 'rt' else token)
                if typ=='t':events[-1]['duration_beats']+=duration;events[-1]['end_measure']=bar
                elif typ=='r':rests.append(dict(onset_beats=time+offset,duration_beats=duration,measure=bar))
                else:
                    pitch=PITCHES[voice][pi] if bar<=6 else None
                    if bar<=6:pi+=1
                    events.append(dict(id=f'hanac:{voice}:{len(events)}',onset_beats=time+offset,duration_beats=duration,measure=bar,beat=offset+1,end_measure=bar,pitch_midi=pitch,page=1 if bar<=10 else 2))
                offset+=duration
            assert offset==4,(voice,bar,offset)
            time+=offset
        parts.append(dict(id=f'hanac:{voice}',song='Hanacpachap cussicuinin',voice=voice,date=1631,period='colonial',edition='Paco Marmol & Manolo Casaus / CPDL 1999',source='data/raw/music/Hanacpachap.pdf',status='manual_visual_transcription_single_pass_requires_independent_review',events=events,rests=rests,bar_codes=bars))
    (ROOT/'data/processed/music.json').write_text(json.dumps(parts,indent=2),encoding='utf8')
    rows=[dict(song=p['song'],voice=p['voice'],**e) for p in parts for e in p['events']]
    with (ROOT/'data/processed/music_events.csv').open('w',newline='',encoding='utf8') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    print({p['voice']:len(p['events']) for p in parts})
if __name__=='__main__':transcribe()
