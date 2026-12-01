"""Visually audited opening seven measures of Palmiero's 2011 examples 1 and 2.

Source: Revista Musical Chilena 65(216), scholarly edition/reproduction of E188 and
E191(b). These are excerpts, not full codex transcriptions. No pitch inference.
"""
from pathlib import Path
import csv,json
from transcribe_hanac import transcribe
ROOT=Path(__file__).resolve().parents[1]
SCORES=[
 dict(key='tupamaro_E188',song='El Tupamaro',folio='E188',source='data/raw/music/Tupamaro_E188_reproduction.jpg',
      violin=[[.25,.75,.25,.75],[.25,.25,.25,.25,1],[.25,.75,.25,.75],[.25,.25,.25,.25,1],[.25,.75,.25,.75],[.25,.25,.25,.25,1],[.25,.75,.25,.75]],bass=[[1,1]]*7),
 dict(key='tuppamaro_E191b',song='El Tuppamaro',folio='E191(b)',source='data/raw/music/Tuppamaro_E191b_reproduction.jpg',
      violin=[[.75,.25,1/3,1/3,1/3],[.75,.25,.5,.5],[.75,.25,1/3,1/3,1/3],[.75,.25,.5,.5],[.75,.25,.5,.5],[.75,.25,.5,.5],[.5,.25,.25,.75,.25]],bass=[[.5,.5,.5,.5]]*7)]

def main():
    transcribe();path=ROOT/'data/processed/music.json';parts=json.loads(path.read_text(encoding='utf8'))
    for score in SCORES:
        for voice in ['violin','bass','voice']:
            ev=[];rests=[]
            if voice=='voice':rests=[dict(onset_beats=0,duration_beats=14,measure=1)]
            else:
                for bar,durations in enumerate(score[voice],1):
                    assert abs(sum(durations)-2)<1e-10
                    offset=0
                    for duration in durations:
                        ev.append(dict(id=f"{score['key']}:{voice}:{len(ev)}",onset_beats=(bar-1)*2+offset,duration_beats=duration,measure=bar,beat=offset+1,end_measure=bar,pitch_midi=None,page=1))
                        offset+=duration
            parts.append(dict(id=f"{score['key']}:{voice}",song=score['song'],voice=voice,date='1782–1785',period='colonial',edition='Tiziana Palmiero, Revista Musical Chilena 65(216), 2011, example 1 or 2',source=score['source'],folio=score['folio'],status='opening_measures_1_to_7_only; manual_visual_transcription_single_pass_requires_independent_review',events=ev,rests=rests))
    path.write_text(json.dumps(parts,indent=2),encoding='utf8')
    rows=[dict(song=p['song'],voice=p['voice'],**e) for p in parts for e in p['events']]
    with (ROOT/'data/processed/music_events.csv').open('w',newline='',encoding='utf8') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    print('Historical parts:',len(parts),'events:',len(rows))
if __name__=='__main__':main()
