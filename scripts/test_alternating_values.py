"""Descriptive exact tests of alternation and paired pitch/hold roles.

Individual-knot runs only. No invented cluster positions, audio, or p-values.
"""
import json
from fractions import Fraction as F
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]

def sign(v):return (v>0)-(v<0)
def zigzag(x):
    d=[sign(b-a) for a,b in zip(x,x[1:])]
    return bool(d) and all(d) and all(a==-b for a,b in zip(d,d[1:]))
def two_levels(x):return len(set(x))==2 and all(a==b for a,b in zip(x,x[2:]))
def affine(x,y):
    pivot=next((i for i in range(1,len(x)) if x[i]!=x[0]),None)
    if pivot is None:return None
    slope=(y[pivot]-y[0])/(x[pivot]-x[0]); intercept=y[0]-slope*x[0]
    if slope and all(slope*a+intercept==b for a,b in zip(x,y)):
        return dict(slope=str(slope),intercept=str(intercept))
def proportional(x,y):
    if min(x)<=0:return None
    scale=y[0]/x[0]
    return str(scale) if scale>0 and all(scale*a==b for a,b in zip(x,y)) else None

def windows(parts,n):
    result=[]
    for p in parts:
        for start in range(len(p['events'])-n+1):
            ev=p['events'][start:start+n]
            if any(e.get('pitch_midi') is None for e in ev):continue
            result.append(dict(song=p['song'],voice=p['voice'],start_measure=ev[0]['measure'],end_measure=ev[-1]['measure'],
                               pitches=[e['pitch_midi'] for e in ev],durations=[e['duration_beats'] for e in ev]))
    return result

def main():
    seq=json.loads((ROOT/'data/processed/sequences.json').read_text())
    kh=json.loads((ROOT/'data/processed/khipus.json').read_text())
    music=json.loads((ROOT/'data/processed/music.json').read_text())
    control=json.loads((ROOT/'data/processed/unrelated_music.json').read_text())
    cords={(k['id'],c['id']):c for k in kh for c in k['cords']}
    target={n:windows(music,n) for n in [4,8]}
    summary=[]; alternations=[]; paired=[]; observed=[]; counts=Counter()
    for n in [4,8]:
        for label,parts in [('historical',music),('bach_control',control)]:
            ws=windows(parts,n)
            summary.append(dict(corpus=label,events=n,pitched_windows=len(ws),strict_up_down_windows=sum(zigzag(w['pitches']) for w in ws),
                                exactly_two_alternating_pitches=sum(two_levels(w['pitches']) for w in ws)))
    for s in seq:
        if s['kind']!='individual_knot':continue
        lookup={k['raw']:k for k in cords[s['khipu'],s['cord']]['knots']}
        knots=[lookup[t] for t in s['tokens']]
        values=[F(k['count_or_turns']) for k in knots]
        positions=[F(str(v)) for v in s['coordinates']]
        gaps=[b-a for a,b in zip(positions,positions[1:])]
        meta=dict(khipu=s['khipu'],cord=s['cord'],sequence_id=s['id'],source=s['source'],row=s['row'])
        for n in [4,8]:
            for feature,features in [('count_or_turns',values),('spacing_cm',gaps)]:
                for start in range(len(features)-n+1):
                    xx=features[start:start+n]; counts[f'{n}_{feature}_windows']+=1
                    if not zigzag(xx):continue
                    counts[f'{n}_{feature}_zigzags']+=1
                    observed.append(dict(**meta,events=n,feature=feature,start=start,values=list(map(str,xx)),two_levels=two_levels(xx)))
                    for reverse in [False,True]:
                        x=xx[::-1] if reverse else xx
                        for t in target[n]:
                            if not zigzag(t['pitches']):continue
                            mapping=affine(x,list(map(F,t['pitches'])))
                            if mapping:
                                alternations.append(dict(**meta,events=n,feature=feature,start=start,reverse=reverse,
                                                         values=list(map(str,x)),two_levels=two_levels(x),mapping=mapping,target=t))
            # Two successive physical knots encode one note's pitch and hold.
            # A four-note comparison needs eight actual knots, never four.
            for start in range(len(values)-2*n+1):
                xx=values[start:start+2*n];counts[f'{n}_paired_source_windows']+=1
                for reverse in [False,True]:
                    x=xx[::-1] if reverse else xx
                    for pitch_first in [True,False]:
                        pitches=x[0::2] if pitch_first else x[1::2]
                        holds=x[1::2] if pitch_first else x[0::2]
                        for t in target[n]:
                            mapping=affine(pitches,list(map(F,t['pitches'])))
                            scale=proportional(holds,[F(str(d)) for d in t['durations']])
                            if mapping and scale:
                                paired.append(dict(**meta,events=n,start=start,reverse=reverse,pitch_first=pitch_first,
                                                   pitch_values=list(map(str,pitches)),hold_values=list(map(str,holds)),
                                                   pitch_mapping=mapping,hold_scale=scale,target=t))
    result=dict(method='Exact rational arithmetic. Both reading directions. Observed alternating counts or gaps require one affine mapping to all target pitches, not individual note fitting. Paired-role test requires exact affine pitch and proportional holds together.',
                limits='Exploratory existing corpus; no new significance claim. Position-based high-low alternation alone is imposed by a rule, not evidence in the knots. Counts mix single-knot counts and long-knot turns and are only an experimental feature. Bach window counts are descriptive; corpus sizes differ.',
                music_summary=summary,source_counts=dict(counts),observed_alternating_khipu_values=observed,alternating_value_matches=alternations,paired_role_matches=paired)
    (ROOT/'reports/sound_patterns/alternating_values.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(dict(music_summary=summary,source_counts=dict(counts),alternation_matches=len(alternations),paired_matches=len(paired)),indent=2))
    for row in alternations[:4]:print(json.dumps(row))
    for row in paired[:3]:print(json.dumps(row))

if __name__=='__main__':main()
